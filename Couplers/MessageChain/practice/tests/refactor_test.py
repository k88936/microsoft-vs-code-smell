import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from Couplers.MessageChain.practice.task import (  # noqa: E402
    Draft,
    InputText,
    Reference,
)


def make_text(value: str) -> InputText:
    text = InputText()
    text.value = value
    return text


def make_reference(resource_url: str) -> Reference:
    reference = Reference()
    reference.resource_url = resource_url
    return reference


class MessageChainRefactorTest(unittest.TestCase):
    """The draft should answer questions about itself, not hand out its inner route."""

    def test_is_empty_decides_from_the_draft_itself(self) -> None:
        self.assertTrue(
            Draft(text=make_text(""), references=[]).is_empty(),
            "a draft with no text and no references is empty",
        )
        self.assertTrue(
            Draft(text=make_text("   "), references=[]).is_empty(),
            "blank text does not count as content, so the draft is still empty",
        )
        self.assertFalse(
            Draft(text=make_text("a caption"), references=[]).is_empty(),
            "a draft with text is not empty",
        )
        self.assertFalse(
            Draft(text=make_text(""), references=[make_reference("art/one.png")]).is_empty(),
            "a draft with references is not empty",
        )

    def test_get_references_exposes_the_stored_references(self) -> None:
        first = make_reference("art/one.png")
        second = make_reference("art/two.png")
        draft = Draft(text=make_text("a caption"), references=[first, second])

        self.assertEqual(
            list(draft.get_references()),
            [first, second],
            "get_references should expose the references stored in the draft",
        )
        self.assertEqual(
            list(Draft(text=make_text(""), references=[]).get_references()),
            [],
            "get_references should stay iterable when the draft holds none",
        )
