"""Unit tests for User value objects."""
import pytest
from src.contexts.users.domain.value_objects import Email, FullName, HashedPassword
from src.shared.exceptions import InvalidValue


class TestEmail:

    def test_valid_emails_are_accepted(self):
        valid = [
            "user@example.com",
            "first.last@domain.org",
            "name+tag@sub.domain.io",
        ]
        for addr in valid:
            assert str(Email(addr)) == addr

    def test_invalid_emails_raise(self):
        invalid = ["notanemail", "missing@", "@nodomain", "no spaces@here.com"]
        for addr in invalid:
            with pytest.raises(InvalidValue):
                Email(addr)

    def test_email_is_immutable(self):
        e = Email("test@example.com")
        with pytest.raises(Exception):
            e.value = "other@example.com"  # frozen dataclass

    def test_emails_with_same_value_are_equal(self):
        assert Email("a@b.com") == Email("a@b.com")

    def test_emails_with_different_values_are_not_equal(self):
        assert Email("a@b.com") != Email("c@d.com")


class TestFullName:

    def test_valid_name_is_accepted(self):
        assert str(FullName("  Ana Torres  ")) == "Ana Torres"

    def test_empty_name_raises(self):
        with pytest.raises(InvalidValue):
            FullName("")

    def test_single_char_name_raises(self):
        with pytest.raises(InvalidValue):
            FullName("A")

    def test_two_char_name_is_valid(self):
        assert FullName("Li").value == "Li"
