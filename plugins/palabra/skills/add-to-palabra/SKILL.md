---
name: add-to-palabra
description: Add Spanish words or phrases to the user’s private Palabra flashcard deck when they say “Add to Palabra”, ask to save Spanish vocabulary, or want to check/update an existing Palabra card.
---

# Add to Palabra

Use the Palabra MCP tools for this workflow.

1. Extract the Spanish word or phrase from the conversation.
2. If the user did not supply an English explanation, write a concise and accurate one.
3. If the user did not supply an example, write one natural Spanish sentence that clearly demonstrates the meaning.
4. Call `find_flashcard` before proposing a save.
5. If no card exists, show the complete Spanish, English, and example fields and ask the user to confirm. Do not call `add_flashcard` until they confirm.
6. If a card exists, show the existing and proposed versions. Ask whether to update the existing card or leave it unchanged. Never create a silent duplicate.
7. After confirmation, call `add_flashcard` or `update_flashcard` as appropriate.
8. Report success concisely and link the user to the Palabra site when the tool returns a site link.

Never claim a card was saved unless the write tool returns success. If a write fails, explain that no partial card was created and offer to retry.
