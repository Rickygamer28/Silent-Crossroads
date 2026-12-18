package io.github.rickygamer28.silentcrossroads.mixinplugin;

import net.neoforged.fml.loading.LoadingModList;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

import java.util.List;
import java.util.Set;

/** Skips mixins into optional mods (Productive Metalworks, Silent Gear Catalog, Reverie Gear) when they aren't installed. */
public class SilentCrossroadsMixinPlugin implements IMixinConfigPlugin {
    private boolean metalworks;
    private boolean catalog;
    private boolean reverie;
    private boolean cataclysm;

    @Override
    public void onLoad(String mixinPackage) {
        metalworks = LoadingModList.get().getModFileById("productivemetalworks") != null;
        catalog = LoadingModList.get().getModFileById("silentgearcatalog") != null;
        reverie = LoadingModList.get().getModFileById("reveriegear") != null;
        cataclysm = LoadingModList.get().getModFileById("cataclysm") != null;
    }

    @Override
    public boolean shouldApplyMixin(String targetClassName, String mixinClassName) {
        if (targetClassName.startsWith("com.drowningfish233.silentgearcatalog.")) return catalog;
        if (targetClassName.startsWith("com.drowningfish233.reveriegear.")) return reverie;
        if (targetClassName.startsWith("com.github.L_Ender.cataclysm.")) return reverie && cataclysm;
        return metalworks || !targetClassName.startsWith("cy.jdkdigital.");
    }

    @Override
    public String getRefMapperConfig() {
        return null;
    }

    @Override
    public void acceptTargets(Set<String> myTargets, Set<String> otherTargets) {}

    @Override
    public List<String> getMixins() {
        return null;
    }

    @Override
    public void preApply(String targetClassName, ClassNode targetClass, String mixinClassName, IMixinInfo mixinInfo) {}

    @Override
    public void postApply(String targetClassName, ClassNode targetClass, String mixinClassName, IMixinInfo mixinInfo) {}
}
