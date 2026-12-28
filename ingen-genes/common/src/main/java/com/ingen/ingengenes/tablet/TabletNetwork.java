package com.ingen.ingengenes.tablet;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import dev.architectury.networking.NetworkManager;
import dev.architectury.platform.Platform;
import dev.architectury.utils.Env;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/**
 * 2.0.72: what the tablet sends. Needs live on the server only, so the screen asks for them about once a second and only
 * while it is open. The server answers only to somebody who holds a tablet, about dinosaurs close to them.
 */
public final class TabletNetwork {
    /** How far the list looks, and how far an open reading keeps up with an animal that walks away. */
    public static final double NEARBY = 48.0D;
    public static final double KEEPS = 64.0D;
    public static final int MOST_LISTED = 40;
    /** Asks for the list instead of one dinosaur. */
    public static final int LIST = -1;

    private TabletNetwork() {}

    /** Client to server: refresh this dinosaur (entity id) or the list. */
    public record Ask(int entity) implements CustomPacketPayload {
        public static final Type<Ask> TYPE = new Type<>(id("tablet_ask"));
        public static final StreamCodec<RegistryFriendlyByteBuf, Ask> CODEC = StreamCodec.of((buf, a) -> buf.writeVarInt(a.entity), buf -> new Ask(buf.readVarInt()));

        @Override
        public Type<Ask> type() { return TYPE; }
    }

    /** Server to client: one dinosaur. {@code open}: the item was just used, show the screen. */
    public record Status(boolean open, DinoStatus status) implements CustomPacketPayload {
        public static final Type<Status> TYPE = new Type<>(id("tablet_status"));
        public static final StreamCodec<RegistryFriendlyByteBuf, Status> CODEC = StreamCodec.of((buf, s) -> {
            buf.writeBoolean(s.open);
            s.status.write(buf);
        }, buf -> new Status(buf.readBoolean(), DinoStatus.read(buf)));

        @Override
        public Type<Status> type() { return TYPE; }
    }

    /** Server to client: the dinosaurs around the player. */
    public record Nearby(boolean open, List<DinoStatus.Line> lines) implements CustomPacketPayload {
        public static final Type<Nearby> TYPE = new Type<>(id("tablet_nearby"));
        public static final StreamCodec<RegistryFriendlyByteBuf, Nearby> CODEC = StreamCodec.of((buf, n) -> {
            buf.writeBoolean(n.open);
            buf.writeCollection(n.lines, (b, l) -> l.write(b));
        }, buf -> new Nearby(buf.readBoolean(), buf.readList(DinoStatus.Line::read)));

        @Override
        public Type<Nearby> type() { return TYPE; }
    }

    private static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, path);
    }

    public static void register() {
        NetworkManager.registerReceiver(NetworkManager.Side.C2S, Ask.TYPE, Ask.CODEC, (ask, context) -> context.queue(() -> {
            if (context.getPlayer() instanceof ServerPlayer player) answer(player, ask.entity());
        }));
        if (Platform.getEnvironment() == Env.CLIENT) {
            com.ingen.ingengenes.client.gui.TabletClient.registerReceivers(); // only loaded on a client
        } else {
            NetworkManager.registerS2CPayloadType(Status.TYPE, Status.CODEC);
            NetworkManager.registerS2CPayloadType(Nearby.TYPE, Nearby.CODEC);
        }
    }

    private static void answer(ServerPlayer player, int entity) {
        if (!DinoTabletItem.heldBy(player)) return;
        if (entity == LIST) sendNearby(player, false);
        else if (player.level().getEntity(entity) instanceof BaseDinoEntity dino && dino.isAlive() && dino.distanceToSqr(player) <= KEEPS * KEEPS) sendStatus(player, dino, false);
    }

    static void sendStatus(ServerPlayer player, BaseDinoEntity dino, boolean open) {
        NetworkManager.sendToPlayer(player, new Status(open, DinoStatus.of(dino)));
    }

    /** The closest ones when there are too many; among them the one that needs help most comes first. */
    static void sendNearby(ServerPlayer player, boolean open) {
        List<BaseDinoEntity> found = player.level().getEntitiesOfClass(BaseDinoEntity.class, player.getBoundingBox().inflate(NEARBY),
                d -> d.isAlive() && d.distanceToSqr(player) <= NEARBY * NEARBY);
        found.sort(Comparator.comparingDouble(player::distanceToSqr));
        List<DinoStatus.Line> lines = new ArrayList<>();
        for (BaseDinoEntity d : found.subList(0, Math.min(MOST_LISTED, found.size()))) lines.add(DinoStatus.Line.of(d, (int) Math.round(Math.sqrt(d.distanceToSqr(player)))));
        lines.sort(Comparator.comparingInt((DinoStatus.Line l) -> -l.severity()).thenComparingInt(DinoStatus.Line::happiness).thenComparingInt(DinoStatus.Line::distance));
        NetworkManager.sendToPlayer(player, new Nearby(open, lines));
    }
}
