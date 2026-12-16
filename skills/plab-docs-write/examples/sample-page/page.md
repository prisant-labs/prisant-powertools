# How to start the demo tool

The script `skills/plab-demo/scripts/tool.py` belongs to the `plab-demo` skill. It prints one word when it is ready. Every setting is in [the other page](other.md).

## How to start it

1. Open the folder that holds the repository.
2. Run the tool with the flag `--go`:

   <!-- expect: ready -->
   ```bash
   python skills/plab-demo/scripts/tool.py --go
   ```

   ```text
   ready to go
   ```
   <!-- ran: exit 0, matched -->

3. Check that the word is there. Nothing else is printed, and no file changes.

## How to publish your change

1. Commit the change on a branch of your own.
2. Send the branch to the remote:

   ```bash
   git push origin my-branch
   ```
   <!-- not run: it publishes to a remote -->

3. Open a pull request from `<your-folder>/notes.md`, and wait for the checks to pass.

## How to tell it worked

A failed start prints a path instead, such as this one, which does not exist:

```text
skills/plab-demo/none.md
```
