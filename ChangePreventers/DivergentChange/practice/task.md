# Introduce

This piece of code is an example of UI Editor logic. (yes, again)

<img src="../../../res/ui-editor.webp">

In general, it can interactively adjust the UI layout.

The team works day and night, and finally, we get a large class with complex logic inside:
* camera move and zoom
* ui tree node operations
* serialize, persistence
* AI integration
* ...

# Task

However, with these features, we often need to do modification in the same place for different reasons.
To simplify the task, let us extract the camera logic into a standalone `CameraManager` class this time.

# Hints

<div class="hint" title="Keep the two locks separate">

Keep the two locks separate. `CameraManager` guards its own camera state with its own `mutex`, so
`UIEditor` must never call a `self.camera_manager.*` command while it holds `self.mutex`. In
`fit_to_window` that means: read the trees under the editor lock, release it, and only then delegate to
`fit_to_bounds`.

</div>
