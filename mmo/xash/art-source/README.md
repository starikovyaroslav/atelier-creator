# Source material substrates — P2 experimental art

The two source JPEGs are original AI-generated flat albedo swatches
(23 Dec 2026, requested production direction), kept at 1024px quality 90.
They are not extracted from any franchise or game. Raw material design:
weathered dark gray warm cast stone/concrete with pores and fine chips;
weathered graphite steel with rust speckles and brushed grain. Both were
requested orthographic, uniform and non-directional, without perspective,
logos, prelit highlights or geometry. No third-party texture bundle.

The generated swatches are inputs, not finished PBR maps.
`atrium_materials.py` makes borders periodic, authors seam and bolt height
masks, adds subtle high-pass substrate roughness, and derives tangent
normal vectors from height. 1024px stone/steel, 512px variations, quantized
128px WAD fallback. Generated TGA files are not committed; build from
source. The approved visual concept is a separate review artifact;
actual screenshots from the native BSP should be compared against it,
not substituted by it.

## R0 Arrakis · 24 Dec 2026

`arrakis-worm-hide.jpg` and `arrakis-sand-ripples.jpg` are original generated
Game material inputs. The former prompt requested orthographic seamless
leathery chitin plates, dark grooves, grit, and muted warm umber, no creature
silhouette/scene/text; the latter requested top-down fine wind-rippled beige
sand without props or perspective. The built-in image generator produced the
sources; converted to 1024px JPEG for version control. Not copied from a
Dune game or film. `build_arrakis_worm.mjs` maps hide, derives darker maw/lip
and ivory colour variants, encodes the bounded native studio meshes;
`build_arrakis.py` derives the normal proxy and WAD/TGA for the sand. These
are artist-designed albedo and approximate normals, not material scans.

## R3 Shift VII material direction
`shift-basalt-v2.jpg`: original square flat albedo generated with the built-in image generator, soot-aged charcoal basalt, muted olive mineral undertone, fine pores and controlled chips, even diffuse lighting, no joints, text, perspective or franchise imagery.
`shift-steel-v2.jpg`: original square flat albedo generated with the built-in image generator, blackened graphite rolled steel, restrained teal patina and oxidation, fine grain, uniform diffuse light, no bolts, seams or symbols.
Converted from original generated images to 1024px JPEG quality 91 as asset inputs. The game will author tile seams, trim and height normals separately. See docs/SHIFT_VII_ART_BIBLE.md. No third-party textures or protected recordings.
