package io.github.rickygamer28.silentcrossroads.client;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.serialization.MapCodec;
import io.github.rickygamer28.silentcrossroads.SilentCrossroads;
import net.minecraft.client.renderer.texture.SpriteContents;
import net.minecraft.client.renderer.texture.atlas.SpriteSource;
import net.minecraft.client.renderer.texture.atlas.SpriteSourceType;
import net.minecraft.client.resources.metadata.animation.FrameSize;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.Resource;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.ResourceMetadata;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayDeque;
import java.util.Optional;

/**
 * Builds each add-on part cast's texture in game from the matching blueprint's own texture: the blueprint's outline
 * is cut through a dark cast plate, the area it encloses is sunk a little, and the lower and right lips of the cut
 * catch the light. So a Flamberge cast shows the Flamberge blueprint's shape. The blueprints are read from the
 * installed mod when the item atlas is built, so nothing of theirs is copied into this mod; if one can't be read, the
 * cast keeps the texture this mod ships (tools/casts.py). The list is assets/silentcrossroads/cast_shapes.json.
 */
public final class CastShapeSource implements SpriteSource {
    public static final CastShapeSource INSTANCE = new CastShapeSource();
    public static final SpriteSourceType TYPE = new SpriteSourceType(MapCodec.unit(INSTANCE));
    private static final ResourceLocation DATA = ResourceLocation.fromNamespaceAndPath(SilentCrossroads.MOD_ID, "cast_shapes.json");

    private CastShapeSource() {}

    @Override
    public SpriteSourceType type() {
        return TYPE;
    }

    @Override
    public void run(ResourceManager manager, Output output) {
        Optional<Resource> data = manager.getResource(DATA);
        if (data.isEmpty()) return;
        JsonObject casts;
        try (InputStreamReader reader = new InputStreamReader(data.get().open(), StandardCharsets.UTF_8)) {
            casts = JsonParser.parseReader(reader).getAsJsonObject().getAsJsonObject("casts");
        } catch (Exception e) {
            SilentCrossroads.LOGGER.warn("Silent Crossroads: couldn't read {}: {}", DATA, e.toString());
            return;
        }
        int made = 0;
        for (var entry : casts.entrySet()) {
            String castId = entry.getKey();
            ResourceLocation blueprint = ResourceLocation.parse(entry.getValue().getAsString());
            ResourceLocation file = blueprint.withPath(p -> "textures/" + p + ".png");
            Optional<Resource> res = manager.getResource(file);
            if (res.isEmpty()) continue;
            int[][] pixels;
            try (InputStream in = res.get().open(); NativeImage img = NativeImage.read(in)) {
                pixels = cast(img, castId.hashCode());
            } catch (Exception e) {
                SilentCrossroads.LOGGER.debug("Couldn't build the {} texture from {}", castId, blueprint, e);
                continue;
            }
            ResourceLocation name = ResourceLocation.fromNamespaceAndPath(SilentCrossroads.MOD_ID, "item/cast/" + castId);
            int size = pixels.length;
            output.add(name, loader -> {
                NativeImage image = new NativeImage(size, size, true);
                for (int y = 0; y < size; y++) {
                    for (int x = 0; x < size; x++) image.setPixelRGBA(x, y, pixels[y][x]);
                }
                return new SpriteContents(name, new FrameSize(size, size), image, ResourceMetadata.EMPTY);
            });
            made++;
        }
        SilentCrossroads.LOGGER.info("Silent Crossroads: built {} cast textures from their blueprints", made);
    }

    /** The cast for one blueprint (first frame, square), as ABGR pixels. */
    static int[][] cast(NativeImage blueprint, int seed) {
        int size = blueprint.getWidth();
        boolean[][] line = new boolean[size][size];
        for (int y = 0; y < size; y++) {
            for (int x = 0; x < size; x++) {
                line[y][x] = ((blueprint.getPixelRGBA(x, y) >>> 24) & 0xFF) > 100;
            }
        }
        // what the outline encloses: everything the outside can't reach without crossing a line
        boolean[][] outside = new boolean[size][size];
        ArrayDeque<int[]> queue = new ArrayDeque<>();
        for (int i = 0; i < size; i++) {
            queue.add(new int[]{i, 0});
            queue.add(new int[]{i, size - 1});
            queue.add(new int[]{0, i});
            queue.add(new int[]{size - 1, i});
        }
        while (!queue.isEmpty()) {
            int[] p = queue.poll();
            int x = p[0], y = p[1];
            if (x < 0 || y < 0 || x >= size || y >= size || outside[y][x] || line[y][x]) continue;
            outside[y][x] = true;
            queue.add(new int[]{x + 1, y});
            queue.add(new int[]{x - 1, y});
            queue.add(new int[]{x, y + 1});
            queue.add(new int[]{x, y - 1});
        }
        java.util.Random rnd = new java.util.Random(seed);
        int[][] rgb = new int[size][size];
        int last = size - 1;
        for (int y = 0; y < size; y++) {
            for (int x = 0; x < size; x++) {
                int v;
                if (x == 0 || y == 0 || x == last || y == last) v = 40;      // rim
                else if (x == 1 || y == 1) v = 76;                           // lit inner bevel
                else if (x == last - 1 || y == last - 1) v = 54;             // shaded inner bevel
                else v = 66 + new int[]{0, 0, 0, -3, 3, -5}[rnd.nextInt(6)];   // lightly mottled plate
                if (!line[y][x] && !outside[y][x]) v -= 22;                  // the enclosed area sits lower
                rgb[y][x] = v;
            }
        }
        for (int y = 0; y < size; y++) {
            for (int x = 0; x < size; x++) {
                if (!line[y][x]) continue;
                if (x + 1 < size && !line[y][x + 1]) rgb[y][x + 1] += 18;
                if (y + 1 < size && !line[y + 1][x]) rgb[y + 1][x] += 18;
            }
        }
        int[][] out = new int[size][size];
        for (int y = 0; y < size; y++) {
            for (int x = 0; x < size; x++) {
                if (line[y][x]) continue;   // cut through
                int v = Math.max(0, Math.min(255, rgb[y][x]));
                int r = v - 2, g = v + 1, b = v + 6;    // the plate's cool steel tint
                out[y][x] = 0xFF000000 | (clamp(b) << 16) | (clamp(g) << 8) | clamp(r);
            }
        }
        return out;
    }

    private static int clamp(int c) {
        return Math.max(0, Math.min(255, c));
    }
}
