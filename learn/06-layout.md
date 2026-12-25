# Lesson 6: From schematic to board

A printed circuit board is layers of copper with insulator between them. Unwanted copper is etched away. The green coating is **solder mask**, and the white print is **silkscreen**.

![top](../docs/images/board_top.png)

## Words

- **Pad:** bare copper where a part is soldered
- **Track:** a copper wire
- **Via:** a plated hole joining layers
- **Plane:** a whole layer given to one net
- **Footprint:** the pattern of pads for one part

## Placement comes first

Good placement makes routing easy, and bad placement makes it impossible. The order used here:

1. Things with a fixed place: mounting holes, connectors at the edges, the antenna hanging off the edge
2. The motion sensor near the centre, away from coils and heat
3. Each regulator with its own parts packed tightly around it
4. Bypass capacitors beside their pins
5. Everything else

## Routing

Two tracks on the same layer cannot cross, so one of them dives through a via to another layer. A program called an autorouter found most paths. It got stuck with two connections left. Swapping two diodes, so that their shared net lay side by side, solved it.

## Four layers

![layers](../docs/images/layer_sandwich.png)

The inner layers are ground and 3.3 V. [More about the layers](../docs/layers.md). Each ground pad needs only one short track and a via.

Look closely at the picture: the small dots spread over the board join the ground areas on all layers.

Next: [Checking and manufacturing](07-manufacturing.md)
