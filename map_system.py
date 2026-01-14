# Map System Module
# Contains map navigation, NPC movement, and pathfinding functions

from collections import deque


def nearest_walkable(structure, cy, cx):
    """Find the nearest walkable cell to (cy, cx)."""
    visited = set()
    q = deque([(cy, cx)])
    visited.add((cy, cx))
    while q:
        y, x = q.popleft()
        if 0 <= y < structure.height and 0 <= x < structure.width and structure.is_walkable(y, x):
            return y, x
        for dy, dx in [(-1,0),(1,0),(0,-1),(0,1)]:
            ny, nx = y + dy, x + dx
            if (ny, nx) not in visited and 0 <= ny < structure.height and 0 <= nx < structure.width:
                visited.add((ny, nx))
                q.append((ny, nx))
    return None, None


def find_path_step(structure, start, target, avoid=None):
    """Return the next step toward target using BFS over walkable cells."""
    if not target:
        return None
    avoid = set(avoid or [])
    sy, sx = start
    ty, tx = target
    if (sy, sx) == (ty, tx):
        return (ty, tx)
    visited = set([start])
    q = deque([(start, None)])  # (pos, first_step)
    while q:
        (y, x), first = q.popleft()
        for dy, dx in [(-1,0),(1,0),(0,-1),(0,1)]:
            ny, nx = y + dy, x + dx
            if (ny, nx) in visited or (ny, nx) in avoid:
                continue
            if not (0 <= ny < structure.height and 0 <= nx < structure.width):
                continue
            if not structure.is_walkable(ny, nx):
                continue
            visited.add((ny, nx))
            step0 = first if first is not None else (ny, nx)
            if (ny, nx) == (ty, tx):
                return step0
            q.append(((ny, nx), step0))
    return None


def compute_city_waypoints(structure):
    """Scan city map for portal-adjacent cells to buildings and return them as waypoints."""
    house_targets = {"fire_station", "hospital", "library", "market", "city_hall"}
    points = set()
    for y in range(structure.height):
        for x in range(structure.width):
            dest = structure.get_portal_destination((y, x))
            if dest:
                name, _ = dest
                if name in house_targets:
                    points.add((y, x))
    # Sort for consistent routing
    return sorted(points)


def compute_home_waypoints(structure):
    """Generate a small loop of waypoints in Home: center + portal-adjacent cells."""
    points = set()
    # center point
    cy, cx = structure.height // 2, structure.width // 2
    ny, nx = nearest_walkable(structure, cy, cx)
    if ny is not None:
        points.add((ny, nx))
    # portal-adjacent targets
    for y in range(structure.height):
        for x in range(structure.width):
            dest = structure.get_portal_destination((y, x))
            if dest:
                # Home portals are on non-walkable border tiles.
                # Use the nearest walkable cell adjacent to the portal as a waypoint.
                wy, wx = nearest_walkable(structure, y, x)
                if wy is not None:
                    points.add((wy, wx))
    pts = sorted(points)
    # ensure at least a few positions; otherwise sample neighbors around center
    if len(pts) < 3:
        for dy, dx in [(-2,0),(2,0),(0,-2),(0,2)]:
            ny, nx = nearest_walkable(structure, cy + dy, cx + dx)
            if ny is not None:
                pts.append((ny, nx))
    return pts


def place_npcs_on_map(world_state):
    """Place NPC markers on the current map based on registry."""
    area = world_state.get('name')
    structure = world_state.get('structure')
    registry = world_state.get('npc_registry')
    if not area or not structure or not registry:
        return
    # Precompute waypoints per area once
    if area == 'city' and not world_state.get('npc_waypoints_city'):
        world_state['npc_waypoints_city'] = compute_city_waypoints(structure)
    if area == 'home' and not world_state.get('npc_waypoints_home'):
        world_state['npc_waypoints_home'] = compute_home_waypoints(structure)

    active = []
    for npc in registry.get(area, []):
        # Center spawn on first placement in any area
        if not getattr(npc, '_initialized', False):
            cy, cx = structure.height // 2, structure.width // 2
            ny, nx = nearest_walkable(structure, cy, cx)
            if ny is not None:
                npc.row, npc.col = ny, nx
            if area == 'city':
                npc._route_idx = 0
            npc._initialized = True
        r, c = npc.row, npc.col
        if 0 <= r < structure.height and 0 <= c < structure.width:
            glyph = getattr(npc, 'glyph', 'N')
            structure._structure[r][c] = glyph
            active.append(npc)
    world_state['active_npcs'] = active


def move_npcs(world_state, player_pos):
    """Move NPCs along waypoints for the current area."""
    area = world_state.get('name')
    structure = world_state.get('structure')
    active = world_state.get('active_npcs', [])
    if not structure or not active:
        return

    if area == 'city':
        waypoints = world_state.get('npc_waypoints_city') or []
    elif area == 'home':
        waypoints = world_state.get('npc_waypoints_home') or []
    else:
        waypoints = []
    if not waypoints:
        return

    for npc in active:
        # restore previous cell
        try:
            structure.restore_cell(npc.row, npc.col)
        except Exception:
            pass
        # choose current target
        idx = getattr(npc, '_route_idx', 0) % len(waypoints)
        target = waypoints[idx]
        # compute next step via BFS
        step = find_path_step(structure, (npc.row, npc.col), target, avoid=[tuple(player_pos)])
        if step:
            nr, nc = step
            npc.row, npc.col = nr, nc
            # if reached target, advance route
            if (nr, nc) == target:
                npc._route_idx = (idx + 1) % len(waypoints)
        # place NPC marker
        glyph = getattr(npc, 'glyph', 'N')
        structure._structure[npc.row][npc.col] = glyph


def find_spawn_cell(structure, preferred):
    """Find a suitable spawn cell, preferring the given location."""
    row = min(max(1, preferred[0]), structure.height - 2)
    col = min(max(1, preferred[1]), structure.width - 2)
    if structure.is_walkable(row, col):
        return row, col

    for i in range(1, structure.height - 1):
        for j in range(1, structure.width - 1):
            if structure.is_walkable(i, j):
                return i, j
    return 1, 1


def resolve_transition(structure, player_pos):
    """Check if player is adjacent to a portal and return destination."""
    y, x = player_pos
    neighbors = [
        (y - 1, x),
        (y + 1, x),
        (y, x - 1),
        (y, x + 1),
    ]

    for ny, nx in neighbors:
        if 0 <= ny < structure.height and 0 <= nx < structure.width:
            destination = structure.get_portal_destination((ny, nx))
            if destination:
                return destination
    return None
