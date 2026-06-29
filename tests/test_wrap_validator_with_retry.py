"""Tests for WrapValidatorWithRetry."""

from __future__ import annotations

from typing import Annotated, Any

import pytest

from pydantic import BaseModel, BeforeValidator, ValidationError, WrapValidatorWithRetry


class TransientError(Exception):
    """Retryable for tests."""


class FatalError(Exception):
    """Non-retryable for tests."""


def test_retries_once_on_configured_exception() -> None:
    calls: list[str] = []

    def flaky(v: Any) -> int:
        calls.append('call')
        if len(calls) == 1:
            raise TransientError('first attempt')
        return int(v)

    class Model(BaseModel):
        a: Annotated[
            int,
            BeforeValidator(flaky),
            WrapValidatorWithRetry(retry_on=(TransientError,)),
        ]

    m = Model(a='7')
    assert m.a == 7
    assert len(calls) == 2


def test_exhausted_retries_propagates_exception() -> None:
    calls: list[str] = []

    def always_fails(v: Any) -> int:
        calls.append('call')
        raise TransientError('still failing')

    class Model(BaseModel):
        a: Annotated[
            int,
            BeforeValidator(always_fails),
            WrapValidatorWithRetry(retry_on=(TransientError,)),
        ]

    with pytest.raises(TransientError, match='still failing'):
        Model(a='1')
    # initial attempt + one retry
    assert len(calls) == 2


def test_non_retryable_exception_passes_through_without_retry() -> None:
    calls: list[str] = []

    def raises_fatal(v: Any) -> int:
        calls.append('call')
        raise FatalError('do not retry')

    class Model(BaseModel):
        a: Annotated[
            int,
            BeforeValidator(raises_fatal),
            WrapValidatorWithRetry(retry_on=(TransientError,)),
        ]

    with pytest.raises(FatalError, match='do not retry'):
        Model(a='1')
    assert len(calls) == 1


def test_validation_error_not_retried_unless_listed() -> None:
    """Default pydantic ValidationError from inner schema is not in retry_on."""

    class Model(BaseModel):
        a: Annotated[int, WrapValidatorWithRetry(retry_on=(TransientError,))]

    with pytest.raises(ValidationError):
        Model(a='not-an-int')


def test_success_without_exception_single_call() -> None:
    calls: list[str] = []

    def ok(v: Any) -> int:
        calls.append('call')
        return int(v) + 1

    class Model(BaseModel):
        a: Annotated[
            int,
            BeforeValidator(ok),
            WrapValidatorWithRetry(retry_on=(TransientError,)),
        ]

    assert Model(a='3').a == 4
    assert len(calls) == 1
