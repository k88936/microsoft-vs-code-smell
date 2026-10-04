# Introduce

<img src="../../../res/rich-text.jpg">
This is an example of a rich text input component for some art agent.
It stores the text and the references separately.

Look at the **collect `urls_to_upload`** part and the **check input not empty** part:
they both depend on the inner structure of the draft.

Imagine that code like this is scattered everywhere, and that we later switch to a more
expressive `Response API` such as

```python
type ContentItem = InputText | Reference


@dataclass
class Draft:
    content: List[ContentItem]
```

then we would have to change a lot of places just to follow the new inner structure.

# Task

* The empty check is needed often, so extract it into a member function.
* For the `urls_to_upload` collection, provide a function that returns an
  `Iterable[Reference]`; that is more reusable than extracting a function that
  collects the whole URL list.
