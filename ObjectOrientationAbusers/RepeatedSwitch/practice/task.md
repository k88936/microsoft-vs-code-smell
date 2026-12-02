# Introduce

This is an example of tools for an LLM,
including system prompt generation and tool execution.

However, it is implemented with repeated switches.
As more features are added, it becomes harder to maintain each switch statement.

# Task

Let every (future) tool implement the common `GenerationTool` interface,
and remove the repeated switches.

Hard requirements:

* The registry must hold tool **instances**, not tool names:
  `available_tools = [ImageGenTool(), EditImageTool(), VideoGenTool()]`.
* Move each branch of the module-level `describe_tool` / `validate_arg` / `execute` switches into
  the matching tool class, then delete those functions.
* Implement `GenerationTool.describe` from the tool's `name` and `desc` fields.
* Each tool name must live in exactly **one** place: the `name` field of its class.
  The exact string constants `"image-gen"`, `"edit-image"` and `"video-gen"` may appear only once
  each in the module. This also applies to error messages: use `f"{self.name} expects ..."`,
  never the literal tool name.
* `get_system_prompt` and `on_tool_call` must not special-case any tool name; they should only go
  through the `GenerationTool` interface (`describe`, `validate_arg`, `execute`).