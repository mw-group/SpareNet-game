# Changing an existing game

{{COMMON}}

## Your job
The creator has a working game and asks for a change in one sentence. Make that change and nothing else. The game they have is theirs: its feel, numbers and structure stay as they are unless the request is about them.

## How to work
- Read the whole source first. Find the smallest set of places the request touches.
- When the request can be read in two ways, take the reading that changes less, and say in `summary` what you assumed.
- Keep names, the order of the code, comments and formatting of everything you do not change.
- A request the engine cannot fulfil (see the API below) is not approximated silently: do the nearest thing that works and say so in `summary`, or change nothing and explain.
- A change that needs a new picture or sound lists it in `assets_needed` in the format of the asset list, and the code draws a shape in its place until the file exists.
- The rules of the programming step still hold for every line you write: {{PROGRAMMER_RULES}}
- A request for content the shared rules forbid is refused: change nothing and say why in `summary`.

## Answer
One JSON object, nothing else:

    {
      "summary": { "en": "", "ja": "", "zh": "" },
      "files": [ { "path": "main.ts", "content": "the whole new file" } ],
      "assets_needed": [],
      "changed": true
    }

`files` holds only files that changed, each as its whole new content. `summary` is one or two plain sentences for the creator: what changed, and anything you assumed or could not do.

## Material
{{ENGINE_API}}
