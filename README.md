# F13 Learning Games

F13 Learning Games turns a short lesson description or a public YouTube video into up to three small, playable learning games. Gemini extracts child-friendly learning activities as structured data. F13 creates the SVG artwork. Fixed browser templates provide the interactions; the model never writes or runs game code.

## How it works

1. A learner, parent, or teacher enters a scenario or a YouTube URL.
2. The server retrieves available captions for YouTube videos and sends the lesson text to Gemini.
3. Gemini returns a structured pack of one to three different game specifications.
4. Local validators check the game rules and IDs before F13 artwork is requested.
5. F13 creates SVG stickers, a diagram scene, or a chart. SVGs are validated before being saved.
6. The browser runs the game with reusable HTML, CSS, and JavaScript templates.

Gemini supplies facts and game values. F13 supplies the vector artwork. The app supplies predictable drag, sort, match, chart, reveal, and feedback behavior.

## Game templates

The generator can choose up to three templates when the lesson supports them:

- **Sequence:** put illustrated steps or events in order.
- **Sorting:** group examples into categories.
- **SVG placement:** drag illustrated pieces to named regions in an F13 scene. This game is skipped if F13 does not return all requested target groups.
- **Chart:** drag individually identified SVG points to represent lesson data. Illustrative values are labeled as such.
- **Matching:** connect related concepts or examples.
- **Predict and reveal:** answer questions to uncover the next illustrated stage from a black SVG silhouette.

These are reusable mechanics rather than model-written mini-apps. CSS animation and SVG group highlighting are visual feedback that can be used within a game, not separate game types by themselves.

## Requirements

- Python 3.10 or newer
- An F13 Espresso API key
- A Gemini API key
- Network access to YouTube captions, Gemini, and F13

## Set up

From the project folder in PowerShell:

```powershell
Copy-Item .env.example .env
notepad .env
python -m pip install -r requirements.txt
```

Add your keys to `.env`:

```text
ESPRESSO_API_KEY=your_f13_key
GEMINI_API_KEY=your_gemini_key
```

`.env` is ignored by Git. Never put API keys in browser files or commit them.

## Run locally

```powershell
python .\pipeline_server.py
```

Open [http://127.0.0.1:8765](http://127.0.0.1:8765), enter a lesson description or a YouTube link, and choose **Create games**. When the games are ready, choose a game card to play. The sample video cards are in `artifacts/game-pipeline/examples.json`.

The server binds to this computer only. Generated game packs and artwork are written under `artifacts/game-pipeline/runs/`; `latest.json` points to the most recent pack. If a pack already exists, **Open last set** loads it without making another API call.

## Add or change sample videos

Edit `artifacts/game-pipeline/examples.json`:

```json
{
  "videos": [
    {
      "title": "Animals for Kids · Farm Animal Sounds",
      "channel": "My Little Star",
      "url": "https://www.youtube.com/watch?v=6ATbwi4kJ0w"
    }
  ]
}
```

Cards use YouTube thumbnails and start generation when selected. A video needs a usable caption track. The server prefers English, then uses the first available language. Caption retrieval relies on `youtube-transcript-api` and may be blocked by YouTube; typed scenarios remain a fallback.

## API routes

- `POST /api/generate` accepts `{"scenario":"..."}` or `{"video_url":"https://..."}` and returns a job ID.
- `GET /api/jobs/{job_id}` returns generation progress and the result path.
- `GET /api/latest` returns the most recent generated pack path.
- Other static files under `artifacts/game-pipeline/` are served by the local server.

The browser does not receive either API key. The server calls Gemini's Interactions API and F13 Espresso's chat-completions API directly with Python's standard-library HTTP client.

## Safety and review

- Game content is data validated against local rules; Gemini does not return executable HTML, CSS, or JavaScript.
- Returned SVGs are parsed and rejected if they contain scripts, event-handler attributes, foreign objects, or external resource references.
- Chart and placement games require identifiable SVG elements. If F13 omits those elements, the affected game is skipped while other valid games can still be played.
- Captions and generated learning facts can be inaccurate. Review a game before using it with children.

## Current sample runs

The two sample videos currently configured are the animal lesson and the Dr. Binocs solar-system lesson. Verified runs produced:

- Animal video: **How a Chicken Grows** (sequence) and **Farm or Ocean Animal?** (sorting). The retrieved English captions were auto-generated; the transcript contains both chicken life stages and ocean animals.
- Solar-system video: **Inner Planet Order** (sequence), **Major or Dwarf Planet?** (sorting), and **Planet Match-Up** (matching). Captions were English and not auto-generated.

All 22 sticker SVGs in these two packs passed the local SVG safety checks. One initial solar-system run lost two games to F13 errors; after adding one bounded retry for temporary failures or invalid SVG responses, the next run produced all three games. Placement is still skipped if F13 does not return the exact requested target groups.

## Experiments

`artifacts/game-pipeline/photo-pair-experiment/index.html` is a separate local demonstration of photo-versus-SVG context, a black-vector-cover answer reveal, and CSS animation on named SVG groups. It is not part of the game generator. Earlier experiments include `temperature-demo.html`, `svg-workbench.html`, and `game-types-prototype.html`.

## Demo recording

See [`SUBMISSION_DEMO.md`](SUBMISSION_DEMO.md) for a timed two-minute walkthrough and narration outline.
