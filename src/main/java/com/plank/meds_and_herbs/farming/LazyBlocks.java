package com.plank.meds_and_herbs.farming;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import org.jetbrains.annotations.Nullable;

/**
 * 按资源位置懒查方块。
 *
 * <p>作物成熟后要变成 meds_and_herbs 本体里的植物方块，但这里不想在编译期依赖本体的
 * Java 类（换版本、改类名就炸），所以只记 id，运行时去注册表取。
 *
 * <p>只缓存<b>查到</b>的结果：查不到（本体没装、或时机太早）不缓存，
 * 免得一次过早的查询把 null 永久钉死。
 */
public final class LazyBlocks {

    private static final Map<ResourceLocation, Block> CACHE = new ConcurrentHashMap<>();

    private LazyBlocks() {
    }

    /**
     * @return 目标方块；注册表里还没有时返回 null。
     */
    @Nullable
    public static Block get(ResourceLocation id) {
        Block cached = CACHE.get(id);
        if (cached != null) {
            return cached;
        }
        Block block = BuiltInRegistries.BLOCK.get(id);
        if (block == null || block == Blocks.AIR) {
            return null;
        }
        CACHE.put(id, block);
        return block;
    }
}
