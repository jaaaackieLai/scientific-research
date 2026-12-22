# Code-only method diagrams

Read this file only when the user restricts the task to code. Its rules take precedence over the other method diagram guidelines.

1. **Sources**. Trace inputs, branches, return values, and callers in the specified implementation. Do not read the paper, original figures, captions, or earlier drafts. All assets and templates bundled with the skill remain available for visual guidance only. Derive the method from the code.
2. **Call order**. Verify the actual call order and record the version, files, and line numbers. Check which version the caller actually loads and what format it returns.
3. **Scope**. Separate training and inference paths first. If the implementation covers only one, state the scope. Use a short title to identify the implementation version and scope.
4. **Content**. Prioritize the effect of each operation and the items it compares.
5. **Review**. Cross-check the entry point and model implementation. Even if the entry point omits optional arguments such as ground truth, show conditional branches that change the core representation and the paths that bypass them.
