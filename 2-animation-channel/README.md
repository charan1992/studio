# 2 · Animation channel (long episodes)

16:9 episodes written in three acts, 12–18 scenes. Made every Sunday from the top line of `ideas.txt`, uploaded private.

- By hand: `python3 ../engine/make.py --format long --idea "Pip builds a boat"`
- Each episode's `story.json` also feeds the picture book and Pip coloring book: `uv run ../3-amazon-kdp/book.py out/<title>/story.json`
- Today's episodes run about 70 s: the small local model writes short narration. A larger model (free LLM APIs in `docs/FREE-STACK.md`) makes longer ones.
