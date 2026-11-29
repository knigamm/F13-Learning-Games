# Two-minute demo walkthrough

## Before recording

1. Start the local app with `python .\pipeline_server.py` and open `http://127.0.0.1:8765`.
2. Use the animal sample card or paste its YouTube link. Wait for the game pack to finish.
3. Keep one sequence and one sorting game open in separate tabs if you want to avoid waiting during the recording.

## Narration and actions

**0:00–0:15 — The idea**
“Lesson Arcade turns a short educational video into a few small games. Gemini structures the lesson; F13 draws the vector artwork; fixed game templates make it playable.”

**0:15–0:35 — Start from a video**
Paste the animal video link and choose **Make my games**. Point out the caption and generation progress.

**0:35–1:05 — Play the sequence**
Open **How a Chicken Grows**. Reorder the egg, chick, young chicken, and adult chicken stickers, then check the answer. Note that each sticker is a separate SVG asset.

**1:05–1:30 — Show variety from one lesson**
Open **Farm or Ocean Animal?** Move the animal stickers into their groups and check. This pack was made from the same video as the sequence game.

**1:30–1:50 — Show a second lesson**
Load the solar-system pack and open **Planet Match-Up**. Connect the planet stickers to their facts. Point out that the same templates adapt to a different video and new F13 artwork.

**1:50–2:00 — Close**
“The generated game is data-driven: the same tested interaction can use different lesson facts, values, and F13 artwork. That’s the pipeline we’re demonstrating.”

If there is time in the live walkthrough, open the separate SVG reveal experiment to show how a correct answer can remove a black copy of the same SVG and reveal the color underneath. Describe it as a visual prototype, not an integrated game in this build.

## Submission checklist

- Record a two-minute screen demo with narration.
- Publish the source repository and this setup guide.
- During the live walkthrough, generate one pack and play two different game types.
- Mention that YouTube captions can fail and that SVG placement/chart games are skipped if F13 omits their target elements.
