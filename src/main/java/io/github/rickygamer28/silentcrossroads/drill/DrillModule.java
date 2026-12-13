package io.github.rickygamer28.silentcrossroads.drill;

import io.github.rickygamer28.silentcrossroads.trait.ModComponents;
import net.minecraft.world.item.ItemStack;

import java.util.HashMap;
import java.util.Map;

/**
 * The drill's upgrade modules. Each module item adds one level when crafted with a drill, up to its maximum.
 * <ul>
 *   <li>speed: +25% mining speed a level (3 levels)</li>
 *   <li>efficiency: 20% less energy a block a level (3 levels)</li>
 *   <li>area: lets the drill mine 5x5 as well as 1x1 and 3x3 (1 level)</li>
 *   <li>capacity: the drill holds 50% more than its battery a level (3 levels)</li>
 * </ul>
 */
public enum DrillModule {
    SPEED("speed", 3),
    EFFICIENCY("efficiency", 3),
    AREA("area", 1),
    CAPACITY("capacity", 3);

    public final String id;
    public final int maxLevel;

    DrillModule(String id, int maxLevel) {
        this.id = id;
        this.maxLevel = maxLevel;
    }

    public int level(ItemStack drill) {
        Map<String, Integer> modules = drill.get(ModComponents.DRILL_MODULES.get());
        return modules == null ? 0 : Math.max(0, Math.min(maxLevel, modules.getOrDefault(id, 0)));
    }

    /** A copy of the drill with this module one level higher, or empty if it's already at its maximum. */
    public ItemStack install(ItemStack drill) {
        int level = level(drill);
        if (level >= maxLevel) return ItemStack.EMPTY;
        ItemStack out = drill.copyWithCount(1);
        Map<String, Integer> modules = new HashMap<>(drill.getOrDefault(ModComponents.DRILL_MODULES.get(), Map.of()));
        modules.put(id, level + 1);
        out.set(ModComponents.DRILL_MODULES.get(), Map.copyOf(modules));
        return out;
    }
}
