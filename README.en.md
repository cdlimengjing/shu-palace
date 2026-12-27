<p align="center">
  <a href="README.md">简体中文</a>　 / 　<strong>English</strong>
</p>

<p align="center">
  <a href="docs/gallery.md"><img width="100%" src="docs/frames/title.webp" alt="锦城雨歇 · 明代成都蜀王府 | After the Rain"></a>
</p>

<p align="center">
  <strong>明代成都蜀王府 · 三维复原短片</strong><br>
  <em>The Shu Princely Palace in Ming Chengdu</em>
</p>

<p align="center">
  <a href="docs/shots.md"><img src="docs/badges/film.svg" alt="03:00 · 1080p · 24 FPS"></a>
  <a href="docs/engineering.md"><img src="docs/badges/tools.svg" alt="Blender · C++ · Three.js"></a>
</p>

<p align="center">
  <a href="docs/gallery.md">Gallery</a> &nbsp;·&nbsp; <a href="docs/history.md">History</a> &nbsp;·&nbsp; <a href="docs/production.md">Making of</a> &nbsp;·&nbsp; <a href="docs/engineering.md">Tools</a>
</p>

**After the Rain** is a three-minute animated reconstruction of Chengdu around 1600. In the morning rain, we follow a porter through the market, cross the Jinshui River and walk the palace axis to Chengyun Hall. The journey ends at a waterside pavilion in the eastern garden.

<p align="center">
  <a href="docs/frames/market.webp"><img width="49%" src="docs/frames/market.webp" alt="A porter approaches the bridge beneath a willow"></a>
  <a href="docs/frames/tea.webp"><img width="49%" src="docs/frames/tea.webp" alt="Tea is served in the garden pavilion"></a>
  <br><sub>00:47　Morning market　 / 　02:49　Tea service</sub>
</p>

## 01　Characters

<p align="center">
  <a href="docs/frames/portrait.webp"><img width="49%" src="docs/frames/portrait.webp" alt="The pear seller in clay, color, sketch and holographic views"></a>
  <a href="docs/frames/gait.webp"><img width="49%" src="docs/frames/gait.webp" alt="Two walk cycles compared, followed by six characters in motion"></a>
  <br><sub>00:12　Hologram　 / 　00:20　Walk tests</sub>
</p>

We began with a single portrait of a pear seller, reconstructed it locally with TripoSR and tested five versions of the walk in Blender. For the final cast, we built six distinct models in **Tripo Studio** — a pear seller, a flatbread vendor, a porter, a guard, a clerk and a maid.

Could the clerk still hold his scroll steady after a change of costume? We kept the hand animation and the scroll in place, then adjusted foot contact for each character’s height, footwear and load. In the opening close-up, a scan line traces the actual contours of the pear seller’s brow, topknot and collar.

[Early tests](docs/试镜说明.txt) · [Hologram](src/overture_mesh.cpp) · [Rigging](src/independent_bind.py) · [Gait](src/cast6_stride.py)

## 02　Architecture

<p align="center">
  <a href="docs/frames/assembly.webp"><img width="49%" src="docs/frames/assembly.webp" alt="Chengyun Hall assembled from timber components"></a>
  <a href="docs/frames/roof.webp"><img width="49%" src="docs/frames/roof.webp" alt="Painted beams and the plaque above the entrance"></a>
  <br><sub>00:00　Assembly　 / 　02:00　Painted beams</sub>
</p>

From the courtyard, a regular grid of columns defines the hall. Under the eaves, **12 variations** of the drip tiles break that rhythm with chipped glaze, worn reliefs and traces of runoff. The sheltered stone along the gallery weathers differently from the paths people cross every day.

[Timber joinery](src/joinery.cpp) · [Tile geometry](src/perf_rooftile.cpp) · [Weathering](src/patina.py)

## 03　Water

![Ducks disturb the reflections between lotus leaves in the eastern garden](docs/frames/water.webp)

The Jinshui River curls around the bridge piers. In the garden pond, raindrops, fish and swimming ducks send ripples across still water. [Archaeological evidence](docs/history.md) informs the pond’s rectangular ring and the revetments. The weather, individual shops and daily routines are artistic interpretations.

[River flow](src/throughflow.cpp) · [Pond wakes](src/pond_wake.py) · [Willows](src/willow.cpp)

## 04　Film Notes

The opening 30 seconds show the production process to *起势*. The next 150 seconds unfold across [30 shots](docs/shots.md) to *重阙*. There is no narration.

This archive includes stills, silent excerpts, production code and verification records. The full film, scenes and source models are excluded. The archive alone cannot render the film. Supporting documents are in Chinese.

<details>
<summary>Check the records for all 4,320 frames</summary>

Run from the repository root with Python 3.11 or later. No media download is required.

```bash
python tools/master.py
```

This checks the shot list and existing records. Verifying the video itself requires the original master. See the [engineering guide](docs/engineering.md).

</details>

[Credits](evidence/制作与素材说明.txt) · [Contact checks](evidence/动作检查.json) · [Delivery report](evidence/交付核验.json)
