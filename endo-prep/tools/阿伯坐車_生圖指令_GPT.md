# 阿伯坐在車裡、窗外風景連續移動｜GPT 生圖指令

共 5 張圖，在同一個新對話裡一張一張生。只生靜態圖，不要請 GPT 生影片。
每一步都重新上傳原圖(阿伯坐車看窗外)，再貼指令；第 2 張改上傳剛生好的第 1 張。
存到 `~/Desktop/衛教影片片段/`，檔名照下面寫。

## 1｜坐車_1車內.png(阿伯和車內，窗外全部變成桃紅色)

```
Edit this image. Replace ONLY everything that is outside the car, seen through the windows, with one flat solid pure magenta #FF00FF. This includes the sky, clouds, mountains, houses, trees, pole, wires and white speed lines, in ALL window areas: the large side window, the small triangular window behind the man's glasses and neck, and the window pieces at the far left edge and the top right corner. The area seen through his glasses lens where it extends past his face is also magenta.

Keep everything inside the car exactly the same: the old man, his hair, glasses, face, shirt, seat belt, hands, trousers, the seats, window frames, door, handle, grab handle and dashboard. Same pose, same size, same position, same lighting, same colors and paper texture, same canvas size and 16:9 framing.

The edges between the car or the man and the magenta must be clean and sharp: no glow, no magenta reflection on the car, no shadow on the magenta. Do not add anything. No text.
```

## 2｜坐車_2車內閉眼.png(眨眼用)

上傳剛生好的「坐車_1車內.png」，貼：

```
Edit this image: change ONLY the old man's eye. His eyelid is now gently closed, as in the middle of a normal relaxed blink. Same small smile. Do not redraw or move anything else: same head, hair, glasses, body, car, colors, paper texture, canvas size and flat magenta #FF00FF windows. No text.
```

## 3｜坐車_3遠山.png(最遠，移動最慢)

```
Use this image only as a reference for style and colors. Draw ONLY the distant background scenery seen through the car window, as one wide panorama that fills the whole canvas: a warm cream evening sky with two or three thin clouds, a long range of blue-gray mountains, and a lower range of green hills in front of it.

Straight side view with a level horizon. The mountain tops are in the upper half of the picture. The green hills continue down to the bottom edge of the canvas. The hills have the same height at the left edge and at the right edge. No single very large peak: many gentle peaks spread evenly.

NO houses, NO trees in front, NO poles, NO wires, NO road, NO car, NO window frame, NO people, NO speed lines, NO motion blur. Same flat paper-cut shapes, same warm colors and paper texture as the reference. Landscape 3:2 canvas, highest resolution available. No text.
```

## 4｜坐車_4房子.png(中間，移動速度中等)

```
Use this image only as a reference for style and colors. Draw ONLY a long row of small-town buildings in eastern Taiwan, as seen straight from the side from a passing car: six or seven different low buildings of one to three floors, cream, gray and ochre walls, orange striped awnings, a few windows, with green and yellow-green bushes and trees between them, and one pink flowering tree.

Straight side view, NO perspective: all buildings stand on the same perfectly horizontal ground line and are about the same scale. Below the ground line, one continuous low cream stone wall runs across the full width, with the same height at the left edge and the right edge. The row fits completely inside the canvas: no building and no tree touches or is cut by the left or right edge. At both ends only the low stone wall reaches the edge of the canvas.

Above and between the buildings: one flat solid pure magenta #FF00FF. NO mountains, NO sky, NO clouds, NO electric poles, NO wires, NO road, NO cars, NO people, NO speed lines, NO motion blur. No signs, no letters, no text. Clean sharp edges against the magenta. Same flat paper-cut shapes, same warm colors and paper texture as the reference. Landscape 3:2 canvas, highest resolution available.
```

## 5｜坐車_5近景.png(最近，移動最快)

```
Use this image only as a reference for style and colors. Draw a sheet of four separate roadside objects, standing side by side in one row on the same horizontal ground line, with wide empty space between them, nothing touching or cropped:

1. One tall concrete electric pole with a short crossbar at the top, no wires
2. One roadside tree with a thin trunk and yellow-green leaves
3. One low round green bush
4. One pink flowering bush

Straight side view, no perspective. NO wires, NO ground, NO road, NO houses, NO people, NO shadow, NO speed lines, NO motion blur, no text. Same flat paper-cut shapes, same warm colors and paper texture as the reference. Landscape 3:2 canvas, highest resolution available. Background: one flat solid pure magenta #FF00FF, clean sharp edges.
```

## 生完先檢查

- 車內：阿伯、椅子、窗框的位置和原圖一樣；每一塊窗戶都是桃紅色，眼鏡後面也是。
- 閉眼：只有眼睛改變。
- 遠山：沒有房子、電線桿；左右兩邊的山一樣高。
- 房子：水平站成一排，左右兩邊沒有被切掉的房子，沒有招牌文字。
- 近景：四樣東西分開，沒有電線。

車內的東西跑掉時回它：

`You changed the man or the car. Start again from the original image and keep every pixel inside the car the same. Only replace the outside scenery with flat magenta #FF00FF.`

房子有透視或被切到時回它：

`Redraw the whole picture as a flat side view. All buildings stand on one horizontal line, and no building touches the left or right edge.`

## 動畫安排(Claude 組，不用給 GPT)

- 車子往右開，窗外風景由右往左連續移動，頭尾接起來不會跳。
- 近的快、遠的慢：遠山幾乎不動，房子中等，電線桿和樹最快。電線由 Claude 畫，跟著電線桿走。
- 車身輕輕上下晃動，阿伯跟著微晃、呼吸、偶爾眨眼；晃動很小，避免看了頭暈。
