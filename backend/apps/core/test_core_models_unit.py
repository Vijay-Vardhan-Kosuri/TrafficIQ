"""Unit tests for core abstract models."""
from apps.core.models import SoftDeleteModel, TimeStampedModel


def test_core_base_models_are_abstract():
    assert TimeStampedModel._meta.abstract is True
    assert SoftDeleteModel._meta.abstract is True
