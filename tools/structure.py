from PIL import Image

im = Image.open("references/github_profile_readme_combined_reference.png").convert("RGB")
W, H = im.size
print("combined", W, H)

BG = (11, 16, 21)


def isbg(c, tol=4):
    return max(abs(a - b) for a, b in zip(c, BG)) <= tol


# rows where more than 60% of pixels differ from bg
rows = []
for y in range(H):
    n = sum(1 for x in range(0, W, 4) if not isbg(im.getpixel((x, y))))
    rows.append(n)

# print band boundaries
prev = None
start = 0
for y, n in enumerate(rows):
    on = n > 40
    if prev is None:
        prev, start = on, y
    elif on != prev:
        if y - start > 3:
            print(("CONTENT" if prev else "gap    "), start, y - 1, "h", y - start)
        prev, start = on, y
if prev:
    print("CONTENT", start, H - 1, "h", H - start)
