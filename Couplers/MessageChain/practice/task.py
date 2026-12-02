from dataclasses import dataclass
from typing import List, Callable, Iterable


class InputText:
    def __init__(self, value: str = "") -> None:
        self.value = value


class Reference:
    def __init__(self, resource_url: str = "") -> None:
        self.resource_url = resource_url

    def to_text(self) -> str:
        return f"[resource: {self.resource_url}]"


@dataclass
class Draft:
    text: InputText
    references: List[Reference]

    def is_empty(self) -> bool:
        return self.text.value.strip() == "" and len(self.references) == 0

    def get_references(self) -> Iterable[Reference]:
        return self.references


class RichTextInputer:
    def __init__(self) -> None:
        self.on_submit: Callable[[Draft], None] = lambda draft: None


def upload(urls_to_upload: List[str]) -> None:
    # fake upload: the real service is outside this example
    print(f"uploading {len(urls_to_upload)} reference(s)")


def on_submit(draft: Draft) -> None:
    # check not empty
    if draft.is_empty():
        raise ValueError

    urls_to_upload = []
    for reference in draft.get_references():
        urls_to_upload.append(reference.resource_url)
    upload(urls_to_upload)


if __name__ == "__main__":
    inputer = RichTextInputer()
    inputer.on_submit = on_submit
    # do something
