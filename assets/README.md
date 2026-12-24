# Assets

The pictures of the game are original and written in code, so there are no drawings to edit by hand. This folder shows what they look like.

## Characters

They are made for the free city mode, which is still being built. Until then, some of them show up in the loading pictures below.

![All 18 characters from the front](characters.png)

Everyone can be seen from the front, the side and the back, walks in two steps and falls over when a car hits them:

![Six characters from the front, walking, from the side, from the back and hit](characters-sides.png)

A character is a short recipe of skin, hair, clothes and extras such as a hat or a bag. To add or change one, edit `CHARACTERS` in [`tools/make_characters.py`](../tools/make_characters.py) and run:

```sh
python3 -m pip install pillow   # once
python3 tools/make_characters.py
```

## Loading pictures

After *Play*, the game shows three of these at random, one after the other:

![All nine loading pictures with their lines of text](loading.png)

They use the characters from above. Every picture is a function in [`tools/make_loading.py`](../tools/make_loading.py). To add or change one, edit it there and run:

```sh
python3 tools/make_loading.py
```
