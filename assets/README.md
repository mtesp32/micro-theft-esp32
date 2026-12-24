# Assets

The pictures of the game are original and written in code, so there are no drawings to edit by hand. This folder shows what they look like.

## Characters

They are made for the free city mode, which is still being built and not part of the game yet.

![All 18 characters from the front](characters.png)

Everyone can be seen from the front, the side and the back, walks in two steps and falls over when a car hits them:

![Six characters from the front, walking, from the side, from the back and hit](characters-sides.png)

A character is a short recipe of skin, hair, clothes and extras such as a hat or a bag. To add or change one, edit `CHARACTERS` in [`tools/make_characters.py`](../tools/make_characters.py) and run:

```sh
python3 -m pip install pillow   # once
python3 tools/make_characters.py
```
