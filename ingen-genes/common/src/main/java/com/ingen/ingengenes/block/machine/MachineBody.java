package com.ingen.ingengenes.block.machine;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jetbrains.annotations.Nullable;

import java.util.HashMap;
import java.util.Map;

/**
 * 2.0.68: size, collision and output area of a machine that fills several blocks. The base block is the lower left
 * one seen from the front; the others extend to the viewer's right and up. Model space: pixels, origin in the middle
 * of the floor, x = viewer's right, z = towards the viewer (that is exactly world space for a machine facing south).
 */
public final class MachineBody {
    private static final Map<String, MachineBody> ALL = new HashMap<>();

    static {
        for (String row : MachineBodyData.ROWS) {
            MachineBody body = new MachineBody(row.split("\\|", -1));
            ALL.put(body.id, body);
        }
    }

    public final String id;
    public final int width;
    public final int height;
    @Nullable
    private final AABB output;
    /** [cell x + cell y * width][facing 2D index] */
    private final VoxelShape[][] shapes;

    private MachineBody(String[] row) {
        this.id = row[0];
        this.width = Integer.parseInt(row[1]);
        this.height = Integer.parseInt(row[2]);
        if (row[3].isEmpty()) {
            this.output = null;
        } else {
            int[] o = ints(row[3]);
            this.output = new AABB(o[0], o[1], o[2], o[3], o[4], o[5]);
        }
        this.shapes = new VoxelShape[width * height][4];
        for (VoxelShape[] cell : shapes) java.util.Arrays.fill(cell, Shapes.empty());
        for (String box : row[4].split(";")) {
            int[] b = ints(box);
            VoxelShape[] cell = shapes[b[0] + b[1] * width];
            double x0 = b[2] / 16.0, y0 = b[3] / 16.0, z0 = b[4] / 16.0, x1 = b[5] / 16.0, y1 = b[6] / 16.0, z1 = b[7] / 16.0;
            add(cell, Direction.SOUTH, Shapes.box(x0, y0, z0, x1, y1, z1));
            add(cell, Direction.WEST, Shapes.box(1 - z1, y0, x0, 1 - z0, y1, x1));
            add(cell, Direction.NORTH, Shapes.box(1 - x1, y0, 1 - z1, 1 - x0, y1, 1 - z0));
            add(cell, Direction.EAST, Shapes.box(z0, y0, 1 - x1, z1, y1, 1 - x0));
        }
        for (VoxelShape[] cell : shapes) {
            for (int i = 0; i < 4; i++) cell[i] = cell[i].optimize();
        }
    }

    private static void add(VoxelShape[] cell, Direction facing, VoxelShape shape) {
        int i = facing.get2DDataValue();
        cell[i] = Shapes.or(cell[i], shape);
    }

    private static int[] ints(String csv) {
        return java.util.Arrays.stream(csv.split(",")).mapToInt(Integer::parseInt).toArray();
    }

    public static MachineBody of(String id) {
        MachineBody body = ALL.get(id);
        if (body == null) throw new IllegalArgumentException("No machine body for " + id);
        return body;
    }

    /** Direction in which the columns grow: the right-hand side of someone looking at the front. */
    public static Direction right(Direction facing) {
        return facing.getCounterClockWise();
    }

    public static BlockPos cell(BlockPos base, Direction facing, int dx, int dy) {
        return base.relative(right(facing), dx).above(dy);
    }

    public VoxelShape shape(int dx, int dy, Direction facing) {
        if (dx >= width || dy >= height) return Shapes.empty();
        return shapes[dx + dy * width][facing.get2DDataValue()];
    }

    public boolean single() {
        return width == 1 && height == 1;
    }

    /** Scale used while the machine has no room for its real size (machines placed before 2.0.68). */
    public float compactScale() {
        return 1.0F / Math.max(width, height);
    }

    /** True if the clicked point is the place where the finished product lies. */
    public boolean isOutput(BlockPos base, Direction facing, boolean formed, Vec3 hit) {
        if (output == null) return false;
        double x = hit.x - base.getX() - 0.5, y = hit.y - base.getY(), z = hit.z - base.getZ() - 0.5;
        double mx = switch (facing) {
            case WEST -> z;
            case NORTH -> -x;
            case EAST -> -z;
            default -> x;
        };
        double mz = switch (facing) {
            case WEST -> -x;
            case NORTH -> -z;
            case EAST -> x;
            default -> z;
        };
        double scale = formed ? 1.0 : compactScale();
        if (formed) mx -= (width - 1) / 2.0;
        double px = mx / scale * 16, py = y / scale * 16, pz = mz / scale * 16;
        // the hit lies on the collision box, which can be in front of the drawn part: depth only has a back limit
        return px >= output.minX - 1 && px <= output.maxX + 1 && py >= output.minY - 1 && py <= output.maxY + 1
                && pz >= output.minZ - 1;
    }
}
