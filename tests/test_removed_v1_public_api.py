"""V1-style validators / validate_arguments removed from the public API."""

import pytest


@pytest.mark.parametrize(
    'name',
    ['validator', 'root_validator', 'validate_arguments'],
)
def test_public_import_raises_import_error(name: str) -> None:
    with pytest.raises(ImportError, match='removed'):
        __import__('pydantic', fromlist=[name]).__getattribute__(name)


def test_deprecated_module_validator_raises() -> None:
    from pydantic.deprecated.class_validators import validator

    with pytest.raises(ImportError, match='field_validator'):
        validator('x')


def test_deprecated_module_root_validator_raises() -> None:
    from pydantic.deprecated.class_validators import root_validator

    with pytest.raises(ImportError, match='model_validator'):
        root_validator(skip_on_failure=True)


def test_deprecated_module_validate_arguments_raises() -> None:
    from pydantic.deprecated.decorator import validate_arguments

    with pytest.raises(ImportError, match='validate_call'):
        validate_arguments(lambda x: x)
