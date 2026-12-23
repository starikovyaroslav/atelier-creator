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
