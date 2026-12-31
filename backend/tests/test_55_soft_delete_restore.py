"""Tests for soft delete restore functionality on Factory and Machine."""
import pytest


@pytest.mark.django_db
def test_soft_delete_and_restore(factory_a):
    factory_a.soft_delete()
    assert factory_a.is_deleted is True
    assert factory_a.deleted_at is not None
    factory_a.restore()
    assert factory_a.is_deleted is False
    assert factory_a.deleted_at is None
