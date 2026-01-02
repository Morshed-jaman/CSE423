from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

import math
import random
from collections import deque

#------------------------------------->>>Treasure Heist 3D: Maze Escape<<<------------------------------

#-------------->>> Terminal event logging <<<---------------
DEBUG_EVENTS = True

_dbg_last = {
    "visible_laser": None,
    "mode": None,
    "Level": None,
}

def event_Log(msg):
    """Print Gameplay events to the terminal"""
    if not DEBUG_EVENTS:
        return
    #--------> Keep logs readable 
    t = glutGet(GLUT_ELAPSED_TIME) / 1000.0 if 'glutGet' in globals() else 0.0
    print(f"[{t:7.2f}s] {msg}")




# ----->> Window / world constants <<---------
WIN_W, WIN_H = 1000, 800

wall_h= 90
wall_t= 25
CELL_SIZE = wall_t* 2

p_rad = 15
col_m= 8

sky = (0.55, 0.75, 1.0)
Fa = (0.14, 0.15, 0.18)
Fb = (0.10, 0.11, 0.13)

wall_c1 = (0.55, 0.40, 0.35)   # --->normal wall
wall_c2 = (0.48, 0.33, 0.28)   # --->slightly darker wall

door_Color = (0.55, 0.25, 0.10)  


laser_Color = (1.0, 0.10, 0.10)

exit_Color = (0.20, 0.95, 0.55)
exit_Border= (0.05, 0.18, 0.08)

police_Color= (0.12, 0.30, 0.95)
police_Border = (0.05, 0.05, 0.10)

text_Color = (1, 1, 1)


# --------------->>> Core game state (LIFE/score/Level) <<<<---------------
# Game state
LIFE  = 5
SCORE = 0
Level = 1
game_over = False

damage_cd = 0.0
Damage_coold= 1.5
top_z = 520


# === >> Camera Or view state <<===
#  -----> View state
view_first_person = False
view_top = False

# ----------->>>>   Orbit camera
theta_cam = 180.0
phi_cam = 10.0
radius_cam = 170.0

level_zoom = 1.0
deg_of_heading= 90.0
direction_of_player = deg_of_heading
min_cam_rad= 160.0
max_cam_rad = 320.0

pos_cam = [0.0, 0.0, 0.0]
xy_cam_forward = [1.0, 0.0]
xy_cam_right = [0.0, 1.0]

#----------->>Player
player_Pos = [0.0, 0.0, 0.0]
deg_of_heading= 0.0
direction_of_player = 0.0
speed_player = 12.0

#----------->>> Cheat mode
cheat_mode = False
cheat_speed_mul = 1.8

#----->> It will prevent double toggle if OS sends repeated events
mouse_last_toggle = 0.0
MOUSE_TOGGLE_COOLDOWN = 0.15

# --------------->> Movement helpers Functions <<--------------
def direction_from_ang_deg(a):
    radians = math.radians(a)
    return math.cos(radians), math.sin(radians)

def update_heading_from_move(dx, dy):
    global deg_of_heading   
    if  abs(dy) < 1e-6 and abs(dx) < 1e-6:
        return
    deg_of_heading= (math.degrees(math.atan2(dy, dx)) % 360.0)


# Total Maze layouts (4 templates) -----------> it can be added later
# --------------------->>>>> MAZE <<<<<-------------------------------
maze1= [
[1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
[1,0,0,0,0,0,1,0,0,0,0,0,0,1,0,0,0,0,0,1],
[1,0,1,1,1,0,1,0,1,1,1,1,0,1,0,1,1,1,0,1],
[1,0,1,0,0,0,0,0,1,0,0,1,0,0,0,0,0,1,0,1],
[1,0,1,0,1,1,1,0,1,0,1,1,1,1,1,1,0,1,0,1],
[1,0,0,0,1,0,0,0,1,0,0,0,0,0,0,1,0,0,0,1],
[1,1,1,0,1,0,1,1,1,1,1,1,1,1,0,1,0,1,1,1],
[1,0,0,0,0,0,1,0,0,0,0,0,0,1,0,0,0,0,0,1],
[1,0,1,1,1,0,1,0,1,1,1,1,0,1,0,1,1,1,0,1],
[1,0,1,0,0,0,0,0,1,0,0,1,0,0,0,0,0,1,0,1],
[1,0,1,0,1,1,1,0,1,0,1,1,1,1,1,1,0,1,0,1],
[1,0,0,0,1,0,0,0,0,0,0,0,0,0,0,1,0,0,0,1],
[1,1,1,0,1,0,1,1,1,1,1,1,1,1,0,1,0,1,1,1],
[1,0,0,0,0,0,1,0,0,0,0,0,0,1,0,0,0,0,0,1],
[1,0,1,1,1,0,1,0,1,1,1,1,0,1,0,1,1,1,0,1],
[1,0,1,0,0,0,0,0,1,0,0,1,0,0,0,0,0,1,0,1],
[1,0,1,0,1,1,1,1,1,0,1,1,1,1,1,1,0,1,0,1],
[1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
[1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
]

maze2 = [
[1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
[1,0,0,0,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,1],
[1,0,1,1,1,1,0,1,0,1,1,1,0,1,0,1,1,1,0,1],
[1,0,1,0,0,0,0,0,0,1,0,0,0,0,0,0,0,1,0,1],
[1,0,1,0,1,1,1,1,0,1,0,1,1,1,1,1,0,1,0,1],
[1,0,0,0,1,0,0,0,0,0,0,0,0,0,0,1,0,0,0,1],
[1,1,1,0,1,0,1,1,1,1,1,1,1,1,0,1,0,1,1,1],
[1,0,0,0,0,0,1,0,0,0,0,0,0,1,0,0,0,0,0,1],
[1,0,1,1,1,0,1,0,1,1,1,1,0,1,0,1,1,1,0,1],
[1,0,0,0,1,0,0,0,0,0,0,1,0,0,0,0,0,1,0,1],
[1,1,1,0,1,1,1,1,1,1,0,1,1,1,1,1,0,1,0,1],
[1,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,1,0,1],
[1,0,1,1,1,1,1,1,0,1,1,1,1,1,1,1,0,1,0,1],
[1,0,0,0,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,1],
[1,1,1,1,1,1,0,1,1,1,1,1,0,1,1,1,1,1,0,1],
[1,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,1],
[1,0,1,1,1,1,1,1,0,1,0,1,1,1,1,1,1,1,0,1],
[1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
[1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
]

maze3 = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,1,0,0,0,0,0,0,1,0,0,0,0,0,0,0,1],
    [1,0,1,0,1,0,1,1,1,1,0,1,0,1,1,1,1,1,0,1],
    [1,0,1,0,0,0,1,0,0,1,0,0,0,1,0,0,0,1,0,1],
    [1,0,1,1,1,0,1,0,1,1,1,1,0,1,0,1,0,1,0,1],
    [1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,1,0,0,0,1],
    [1,1,1,1,1,1,1,0,1,0,1,1,1,1,0,1,1,1,0,1],
    [1,0,0,0,0,0,1,0,0,0,0,0,0,1,0,0,0,1,0,1],
    [1,0,1,1,1,0,1,1,1,1,1,1,0,1,1,1,0,1,0,1],
    [1,0,1,0,0,0,0,0,0,0,0,1,0,0,0,1,0,1,0,1],
    [1,0,1,0,1,1,1,1,1,1,0,1,1,1,0,1,0,1,0,1],
    [1,0,0,0,0,0,0,0,0,1,0,0,0,1,0,0,0,0,0,1],
    [1,0,1,1,1,1,1,1,0,1,1,1,0,1,1,1,1,1,0,1],
    [1,0,0,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1],
    [1,1,1,1,1,1,0,1,1,1,0,1,1,1,0,1,0,1,1,1],
    [1,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,1],
    [1,0,1,1,1,1,1,1,0,1,1,1,1,1,1,1,1,1,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
]

maze4 = [
[1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
[1,0,0,0,0,0,1,0,0,0,0,0,0,1,0,0,0,0,0,1],
[1,0,1,1,1,0,1,0,1,1,1,1,0,1,0,1,1,1,0,1],
[1,0,1,0,0,0,1,0,1,0,0,1,0,1,0,0,0,1,0,1],
[1,0,1,0,1,1,1,0,1,0,1,1,0,1,1,1,0,1,0,1],
[1,0,0,0,1,0,0,0,0,0,0,0,0,0,0,1,0,0,0,1],
[1,1,1,0,1,0,1,1,1,1,1,1,1,1,0,1,0,1,1,1],
[1,0,0,0,0,0,1,0,0,0,0,0,0,1,0,0,0,0,0,1],
[1,0,1,1,1,0,1,0,1,1,1,1,0,1,0,1,1,1,0,1],
[1,0,1,0,0,0,0,0,1,0,0,1,0,0,0,0,0,1,0,1],
[1,0,1,0,1,1,1,0,1,0,1,1,1,1,1,1,0,1,0,1],
[1,0,0,0,1,0,0,0,1,0,0,0,0,0,0,1,0,0,0,1],
[1,1,1,0,1,0,1,1,1,1,1,1,1,1,0,1,0,1,1,1],
[1,0,0,0,0,0,1,0,0,0,0,0,0,1,0,0,0,0,0,1],
[1,0,1,1,1,0,1,0,1,1,1,1,0,1,0,1,1,1,0,1],
[1,0,1,0,0,0,1,0,1,0,0,1,0,1,0,0,0,1,0,1],
[1,0,1,0,1,1,1,0,1,0,1,1,0,1,1,1,0,1,0,1],
[1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
[1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
]

mazes = [maze1, maze2, maze3, maze4]
maze = mazes[0]

door_Positions = []  # --------->>> randomized per Level
boundary_wall = []
width_maze = 0
height_maze = 0
x_maze_offset= 0
y_maze_offset= 0



def center_cell(i, j):
    x = x_maze_offset+ j * CELL_SIZE + CELL_SIZE/2
    y = y_maze_offset+ i * CELL_SIZE + CELL_SIZE/2
    return x, y

def cell_player():
    rows, cols = len(maze), len(maze[0])
    j = int((player_Pos[0] - x_maze_offset) / CELL_SIZE)
    i = int((player_Pos[1] - y_maze_offset) / CELL_SIZE)
    i = max(0, min(rows-1, i))
    j = max(0, min(cols-1, j))
    return i, j

def reach_bfs(si, sj): #path finding use BFS
    rows, cols = len(maze), len(maze[0])
    vis = [[False]*cols for _ in range(rows)]
    q = deque([(si, sj)])
    vis[si][sj] = True
    while q:
        i, j = q.popleft()
        for di, dj in [(1,0),(-1,0),(0,1),(0,-1)]:
            ni, nj = i+di, j+dj
            if 0 <= ni < rows and 0 <= nj < cols and (not vis[ni][nj]) and maze[ni][nj] == 0:
                vis[ni][nj] = True
                q.append((ni, nj))
    return vis

def first_cell_find(mz):
    rows, cols = len(mz), len(mz[0])
    for i in range(rows):
        for j in range(cols):
            if mz[i][j] == 0:
                return i, j
    return None

# ========== >> Level maze selection and door placement  <<<========
def maze_choose_level():
    global maze

    for k in range(len(mazes)):
        candidate = mazes[(Level - 1 + k) % len(mazes)]
        start = first_cell_find(candidate)
        if start is None:
            continue

        # ---->doors opening
        maze = [row[:] for row in candidate]

        # ----->random doors
        door_generation_randomly(maze, 3, start_Cell = start, min_dis_From_start = 2)

        # ------>doors initially closed
        for di, dj in door_Positions:
            maze[di][dj] = 1

        event_Log(f"Doors this Level (cells): {door_Positions}")

        
        init_boundary_wall()

        si, sj = start
        cx, cy =center_cell(si, sj)
        player_Pos[0], player_Pos[1], player_Pos[2] = cx, cy, 0.0

        #----> ensure at least one other open cell to reachable
        reachable = reach_bfs(si, sj)
        ok = False
        rows, cols = len(maze), len(maze[0])
        for i in range(rows):
            for j in range(cols):
                if maze[i][j] == 0 and reachable[i][j] and (i, j) != (si, sj):
                    ok = True
                    break
            if ok:
                break

        if ok:
            return
    #----->Fallback (if all mazes fail)
    maze = [row[:] for row in mazes[0]]
    start = first_cell_find(maze)
    if start is None:
        init_boundary_wall()
        start_init_Player()
        return

    door_generation_randomly(maze, 3, start_Cell=start, min_dis_From_start=2)
    for di, dj in door_Positions:
        maze[di][dj] = 1

    event_Log(f"Doors this Level <Cells>: {door_Positions}")


    init_boundary_wall()
    start_init_Player()


def maze_level_apply():
    maze_choose_level()

def cell_door(i, j):
    return (i, j) in door_Positions

def proper_cell_door(mz, i, j):
    
    rows, cols = len(mz), len(mz[0])
    if not (1 <= i < rows-1 and 1 <= j < cols-1):
        return False
    
    if mz[i][j] != 1:
        return False

    horiz = (mz[i][j-1] == 0 and mz[i][j+1] == 0 and mz[i-1][j] == 1 and mz[i+1][j] == 1)
    vert  = (mz[i-1][j] == 0 and mz[i+1][j] == 0 and mz[i][j-1] == 1 and mz[i][j+1] == 1)
    return horiz or vert

def door_generation_randomly(maze, door_count=3, start_Cell=None, min_dis_From_start=2):
    
    global door_Positions

    rows, cols = len(maze), len(maze[0])
    si, sj = start_Cell if start_Cell is not None else (-999, -999)

    def far_enough(i, j):
        return abs(i - si) + abs(j - sj) >= min_dis_From_start

   #------->>proper door cells select
    candidates = []
    for i in range(1, rows-1):
        for j in range(1, cols-1):
            if not proper_cell_door(maze, i, j):
                continue
            if start_Cell is not None and (not far_enough(i, j)):
                continue
            candidates.append((i, j))

    # ------->>relax distance rule (alwways place the doors)
    if len(candidates) < door_count:
        candidates = []
        for i in range(1, rows-1):
            for j in range(1, cols-1):
                if proper_cell_door(maze, i, j):
                    candidates.append((i, j))

    # ------>>any wall cell
    if len(candidates) < door_count:
        candidates = [(i, j) for i in range(rows) for j in range(cols) if maze[i][j] == 1]

    door_Positions = random.sample(candidates, door_count)

# ==================>>   Treasures (3 normal + KEY + BIG)  <<====================
# ---------->>treasures
treasures = []
draw_treasure_r = 16.0
pick_treasure_r= 22.0

# ------>>Special treasures
special_treasure_TTL = 30.0
treasure_respawn= False    

score_key = 15
score_big = 25
life_big_gain = 1

got_key = False
door_opened = set()

exit_pos= None
r_exit = 30.0

#=== >> Minimap Variables <<====
#Minimap
minimap_ON = True
minimap_X, minimap_Y = 20, 20     # bottom-left corner (screen coords)
minimap_W, minimap_H = 200, 200
minimap_padding = 6


# === >> Lasers (diagonal lines + blinking) << ===
#----->lasers
lasers_l = []
visible_laser = True
blink_laser_time = 0.0
laser_start_Delay = 2.0
#---------->>Base laser
base_laser_ON_Time  = 0.65
base_laser_OFF_Time = 3.80

laser_dec_Per_level = 0.08
LASER_MIN_TIME      = 0.35

# ---------------->>>> laser_ON_time and laser_OFF_time will be set by apply_laser_difficulty_for_level() functions
laser_ON_time  = base_laser_ON_Time
laser_OFF_time = base_laser_OFF_Time




# ========>> For Police AI (BFS chase and patrol movement) <<===
# --------->>Police
police_list = []
police_count_s = 2
police_repath = 0.25

speed_police = 0.35
speed_police_pl = 0.08
accel_police = 0.20
max_police_mul = 1.3

start_chase_level = 2
start_chase_prob = 0.10
chase_prob_step  = 0.10
max_chase_prob  = 0.90

#----->>Level UI
level_banner_t = 0.0
level_update_t = 1.6

level_complete_t = 0.0
level_update_com_t = 1.2

time_last = 0.0


def init_3d():
    glEnable(GL_DEPTH_TEST)
    init_boundary_wall()

def init_boundary_wall():
    global boundary_wall, width_maze, height_maze, x_maze_offset, y_maze_offset
    rows = len(maze)
    cols = len(maze[0])

    x_maze_offset = -cols * wall_t
    y_maze_offset = -rows * wall_t
    width_maze  = cols * CELL_SIZE
    height_maze = rows * CELL_SIZE

    boundary_wall = []
    for i in range(rows):
        for j in range(cols):
            if maze[i][j] == 1:
                is_door = (i, j) in door_Positions
                x = x_maze_offset+ j * CELL_SIZE
                y = y_maze_offset+ i * CELL_SIZE
                boundary_wall.append((x-2, y-2, x+CELL_SIZE + 2, y + CELL_SIZE + 2, is_door))

def start_init_Player():
    for p in range(len(maze)):
        for m in range(len(maze[0])):
            if maze[p][m] == 0:
                cx, cy = center_cell(p, m)
                player_Pos[0], player_Pos[1], player_Pos[2] = cx, cy, 0.0
                return


# ===>>> Collision helpers (player vs wall AABBs) <<<===
def wall_in_point(x, y):         #--------->>collision
    effective_radius = p_rad - col_m
    for min_x, min_y, max_x, max_y, _ in boundary_wall:

        if (x + effective_radius > min_x and
            x - effective_radius < max_x and
            y + effective_radius > min_y and
            y - effective_radius < max_y):
            return True
    return False

def wall_collision_check(new_x, new_y):
    cx, cy = player_Pos[0], player_Pos[1]

    if wall_in_point(new_x, new_y):
        if not wall_in_point(new_x, cy):
            return new_x, cy, True
        if not wall_in_point(cx, new_y):
            return cx, new_y, True
        return cx, cy, False
    return new_x, new_y, True

def player_world_move(dx, dy):
    nx = player_Pos[0] + dx
    ny = player_Pos[1] + dy
    fx, fy, ok = wall_collision_check(nx, ny)
    player_Pos[0], player_Pos[1] = fx, fy
    return ok



# ===>> Camera matrices for (top / first / third) <<===
def setupCamera():
    global pos_cam, xy_cam_forward, xy_cam_right

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()

    if view_top:
        margin = max(width_maze, height_maze) * 0.55
        glOrtho(x_maze_offset- margin,
                x_maze_offset+ width_maze + margin,
                y_maze_offset- margin,
                y_maze_offset+ height_maze + margin,
                0.1, 2500)
        
    elif view_first_person:
        gluPerspective(70, WIN_W / float(WIN_H), 0.1, 2500)

    else:
        gluPerspective(45, WIN_W / float(WIN_H), 0.1, 2500)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if view_top:
        cx = x_maze_offset+ width_maze/2
        cy = y_maze_offset+ height_maze/2
        gluLookAt(cx, cy, top_z, cx, cy, 0, 0, 1, 0)
        return

    if view_first_person:
        fx, fy = direction_from_ang_deg(deg_of_heading)
        ex, ey, ez = player_Pos[0], player_Pos[1], 70
        gluLookAt(ex, ey, ez, ex + fx*14, ey + fy*14, ez, 0, 0, 1)

        xy_cam_forward = [fx, fy]
        xy_cam_right = [fy, -fx]
        pos_cam = [ex, ey, ez]
        return

    r = max(min_cam_rad, min(max_cam_rad, radius_cam * level_zoom))
    th = math.radians(theta_cam)
    ph = math.radians(phi_cam)

    cx = player_Pos[0] + r * math.cos(ph) * math.cos(th)
    cy = player_Pos[1] + r * math.cos(ph) * math.sin(th)
    cz = 85 + r * math.sin(ph)

    pos_cam = [cx, cy, cz]

    vx = player_Pos[0] - cx
    vy = player_Pos[1] - cy
    vlen = math.sqrt(vx*vx + vy*vy)
    if vlen < 1e-6:
        xy_cam_forward = [1.0, 0.0]
    else:
        xy_cam_forward = [vx / vlen, vy / vlen]

    xy_cam_right = [xy_cam_forward[1], -xy_cam_forward[0]]
    gluLookAt(cx, cy, cz, player_Pos[0], player_Pos[1], 45, 0, 0, 1)


# =====================>>>> 2D text helpers (HUD / centered banner) <<<<=======================
def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WIN_W, 0, WIN_H)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_center_text(text, y, font=GLUT_BITMAP_TIMES_ROMAN_24):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WIN_W, 0, WIN_H)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    x = WIN_W/2 - (len(text) * 7)
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


#============>> Minimap Drawing <<==============
def draw_minimap():
    if not minimap_ON:
        return

    rows, cols = len(maze), len(maze[0])

    # cell size in pixels (fit inside minimap box)
    cell_w = (minimap_W - 2*minimap_padding) / cols
    cell_h = (minimap_H - 2*minimap_padding) / rows

    # ---- switch to 2D overlay ----
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WIN_W, 0, WIN_H)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    # ---->> background box
    glColor3f(0.05, 0.05, 0.05)
    glBegin(GL_QUADS)
    glVertex2f(minimap_X, minimap_Y)
    glVertex2f(minimap_X + minimap_W, minimap_Y)
    glVertex2f(minimap_X + minimap_W, minimap_Y + minimap_H)
    glVertex2f(minimap_X, minimap_Y + minimap_H)
    glEnd()

    # ----->> convert cell To pixel rect
    def cell_Rect(i, j):
        X0 = minimap_X + minimap_padding + j * cell_w
        Y0 = minimap_Y + minimap_padding + (rows - 1 - i) * cell_h  # ----->>>invert i for top-down
        return X0, Y0, X0 + cell_w, Y0 + cell_h

    # ----->> draw maze cells
    for i in range(rows):
        for j in range(cols):
            X0, Y0, x1, y1 = cell_Rect(i, j)

            if maze[i][j] == 1:
                # For wall
                glColor3f(0.35, 0.35, 0.35)
            else:
                # for path
                glColor3f(0.12, 0.12, 0.12)

            glBegin(GL_QUADS)
            glVertex2f(X0, Y0); glVertex2f(x1, Y0); glVertex2f(x1, y1); glVertex2f(X0, y1)
            glEnd()

    # ---->> doors (only show if still closed)
    if not got_key:
        glColor3f(*door_Color)
        for (di, dj) in door_Positions:
            if 0 <= di < rows and 0 <= dj < cols:
                X0, Y0, x1, y1 = cell_Rect(di, dj)
                glBegin(GL_QUADS)
                glVertex2f(X0, Y0); glVertex2f(x1, Y0); glVertex2f(x1, y1); glVertex2f(X0, y1)
                glEnd()

    # ---->> for exit
    try:
        exit_i, exit_j = world_to_cell(exit_pos[0], exit_pos[1])
        if 0 <= exit_i < rows and 0 <= exit_j < cols:
            glColor3f(0.0, 0.9, 1.0)
            X0, Y0, x1, y1 = cell_Rect(exit_i, exit_j)
            glBegin(GL_QUADS)
            glVertex2f(X0, Y0); glVertex2f(x1, Y0); glVertex2f(x1, y1); glVertex2f(X0, y1)
            glEnd()
    except:
        pass

    # treasures
    glColor3f(1.0, 0.84, 0.0)
    for t in treasures:
        ti, tj = world_to_cell(t["x"], t["y"])
        if 0 <= ti < rows and 0 <= tj < cols:
            X0, Y0, x1, y1 = cell_Rect(ti, tj)
            # draw smaller square inside cell
            mx0 = X0 + cell_w*0.25; my0 = Y0 + cell_h*0.25
            mx1 = x1 - cell_w*0.25; my1 = y1 - cell_h*0.25
            glBegin(GL_QUADS)
            glVertex2f(mx0, my0); glVertex2f(mx1, my0); glVertex2f(mx1, my1); glVertex2f(mx0, my1)
            glEnd()

    # police
    glColor3f(1.0, 0.21, 0.21)
    for p in police_list:
        pi, pj = world_to_cell(p["x"], p["y"])
        if 0 <= pi < rows and 0 <= pj < cols:
            X0, Y0, x1, y1 = cell_Rect(pi, pj)
            mx0 = X0 + cell_w*0.25; my0 = Y0 + cell_h*0.25
            mx1 = x1 - cell_w*0.25; my1 = y1 - cell_h*0.25
            glBegin(GL_QUADS)
            glVertex2f(mx0, my0); glVertex2f(mx1, my0); glVertex2f(mx1, my1); glVertex2f(mx0, my1)
            glEnd()

    # player (center dot)
    glColor3f(0.2, 1.0, 0.2)
    pi, pj = world_to_cell(player_Pos[0], player_Pos[1])
    if 0 <= pi < rows and 0 <= pj < cols:
        X0, Y0, x1, y1 = cell_Rect(pi, pj)
        mx0 = X0 + cell_w*0.35; my0 = Y0 + cell_h*0.35
        mx1 = x1 - cell_w*0.35; my1 = y1 - cell_h*0.35
        glBegin(GL_QUADS)
        glVertex2f(mx0, my0); glVertex2f(mx1, my0); glVertex2f(mx1, my1); glVertex2f(mx0, my1)
        glEnd()

    # ---->> restore matrices <<----
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


# ===>> Rendering: floor / maze / entities <<===
def draw_floor_checker():
    start, end, step = -820, 820, 80
    glBegin(GL_QUADS)
    rr = 0
    for y in range(start, end, step):
        cc = 0
        for x in range(start, end, step):
            glColor3f(*(Fa if (rr+cc)%2==0 else Fb))
            glVertex3f(x, y, 0)
            glVertex3f(x+step, y, 0)
            glVertex3f(x+step, y+step, 0)
            glVertex3f(x, y+step, 0)
            cc += 1
        rr += 1
    glEnd()

def draw_door(x, y, z, CELL_SIZE, wall_t, wall_h, orientation):
    door_width  = CELL_SIZE * 0.4
    door_height = CELL_SIZE * 0.7

    glColor3f(*door_Color)

    if orientation == 'vertical':
        glPushMatrix()
        glTranslatef(x, y + wall_t / 2, z + wall_h / 2)
        glScalef(door_width, wall_t * 0.5, door_height)
        glutSolidCube(1.0)
        glPopMatrix()

    else:
        glPushMatrix()
        glTranslatef(x + wall_t / 2, y, z + wall_h / 2)
        glScalef(wall_t * 0.5, door_width, door_height)
        glutSolidCube(1.0)
        glPopMatrix()



def draw_maze():
    rows, cols = len(maze), len(maze[0])

    for i in range(rows):
        for j in range(cols):
            if maze[i][j] != 1:
                continue

            x = x_maze_offset + j * CELL_SIZE
            y = y_maze_offset + i * CELL_SIZE

            glPushMatrix()
            glTranslatef(x + CELL_SIZE/2, y + CELL_SIZE/2, wall_h/2)

            # ---- SAME door logic ----
            if (not got_key) and cell_door(i, j):
                glColor3f(*door_Color)
            else:
                # ---- EVEN / ODD wall color ----
                if (i + j) % 2 == 0:
                    glColor3f(*wall_c1)
                else:
                    glColor3f(*wall_c2)

            glScalef(CELL_SIZE, CELL_SIZE, wall_h)
            glutSolidCube(1.0)

            glPopMatrix()


def draw_player():
    global direction_of_player
    if view_first_person:
        return

    if view_top:
        glPushMatrix()
        glTranslatef(player_Pos[0], player_Pos[1], player_Pos[2] + 5)
        glColor3f(0.85, 0.2, 0.2)
        glPushMatrix()
        glRotatef(90, 1, 0, 0)
        glutSolidCylinder(p_rad, 5, 16, 1)
        glPopMatrix()
        glPopMatrix()
        return

    glPushMatrix()
    glTranslatef(player_Pos[0], player_Pos[1], player_Pos[2])
    glRotatef(direction_of_player, 0, 0, 1)
    glRotatef(-90, 0, 0, 1)

    glPushMatrix()
    glColor3f(0.98, 0.8, 0.7)
    glTranslatef(0, 0, 70)
    glutSolidSphere(10, 16, 16)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0, 0, 45)
    glColor3f(0.85, 0.2, 0.2)
    glScalef(20, 12, 30)
    glutSolidCube(1.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0, 5.5, 50)
    glColor3f(1.0, 1.0, 0.0)
    glScalef(18, 1.4, 10)
    glutSolidCube(1.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0, 0, 34)
    glColor3f(0.2, 0.1, 0.0)
    glScalef(22, 13, 3)
    glutSolidCube(1.0)
    glPopMatrix()

    for side in [12, -12]:
        glPushMatrix()
        glColor3f(0.85, 0.2, 0.2)
        glTranslatef(side, 0, 45)
        glScalef(4, 4, 20)
        glutSolidCube(1.0)
        glPopMatrix()

        glPushMatrix()
        glColor3f(0.98, 0.8, 0.7)
        glTranslatef(side, 0, 34)
        glutSolidSphere(2.3, 12, 12)
        glPopMatrix()

    for side in [7, -7]:
        glPushMatrix()
        glColor3f(0.8, 0.7, 0.5)
        glTranslatef(side, 0, 15)
        glScalef(6, 6, 30)
        glutSolidCube(1.0)
        glPopMatrix()

    for side in [7, -7]:
        glPushMatrix()
        glColor3f(0.2, 0.1, 0.0)
        glTranslatef(side, 3.0, 2)
        glScalef(7, 10, 4)
        glutSolidCube(1.0)
        glPopMatrix()

    glPushMatrix()
    glColor3f(0.98, 0.8, 0.7)
    glTranslatef(0, 0, 65)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 4, 4, 5, 10, 2)
    glPopMatrix()

    glPopMatrix()



def world_to_cell(x, y):
    rows, cols = len(maze), len(maze[0])
    j = int((x - x_maze_offset) / CELL_SIZE)
    i = int((y - y_maze_offset) / CELL_SIZE)
    i = max(0, min(rows-1, i))
    j = max(0, min(cols-1, j))
    return i, j

def cell_exit():
    if exit_pos is None:
        return None
    return world_to_cell(exit_pos[0], exit_pos[1])

def door_open_all():
    global got_key, door_opened, maze
    got_key= True
    rows, cols = len(maze), len(maze[0])
    before = len(door_opened)
    for (i, j) in door_Positions:
        if 0 <= i < rows and 0 <= j < cols and maze[i][j] == 1:
            maze[i][j] = 0
            door_opened.add((i, j))
    init_boundary_wall()

def cell_reachable_pick(reachable, min_dist2=260**2, avoid_xy=None):
    
    ex = cell_exit()
    rows, cols = len(maze), len(maze[0])

    def collect(min_d2):
        c = []
        for i in range(rows):
            for j in range(cols):
                if maze[i][j] != 0:
                    continue
                if reachable is not None and not reachable[i][j]:
                    continue
                if ex is not None and (i, j) == ex:
                    continue

                x, y =center_cell(i, j)

                if avoid_xy is not None:
                    ax, ay = avoid_xy
                    if abs(x-ax) < 1e-6 and abs(y-ay) < 1e-6:
                        continue

                d2 = (x-player_Pos[0])**2 + (y-player_Pos[1])**2
                if (min_d2 is None) or (d2 >= min_d2):
                    c.append((x, y))
        return c

    c = collect(min_dist2)
    if c:
        return random.choice(c)

    c = collect(140**2)
    if c:
        return random.choice(c)

    c = collect(None)
    if c:
        return random.choice(c)

    return None

def special_respawn(reachable, now):
    types_present = {t.get("type", "NORMAL") for t in treasures}

    if "KEY" not in types_present:
        pos = cell_reachable_pick(reachable)
        if pos:
            treasures.append({"x": pos[0], "y": pos[1], "z": 18,
                              "type": "KEY", "expire": now +treasure_respawn})

    if "BIG" not in types_present:
        pos = cell_reachable_pick(reachable)
        if pos:
            treasures.append({"x": pos[0], "y": pos[1], "z": 18,
                              "type": "BIG", "expire": now +treasure_respawn})

def special_treasure_update(now):
    global treasures
    keep = []
    removed_any = False

    for t in treasures:
        ttype = t.get("type", "NORMAL")
        if ttype in ("KEY", "BIG"):
            if now > t.get("expire", 0):
                removed_any = True
                continue
        keep.append(t)

    treasures = keep

    if treasure_respawn and removed_any:
        si, sj = cell_player()
        reachable = reach_bfs(si, sj)
        special_respawn(reachable, now)

def big_treasure_spawn():
    global treasures
    treasures = []
    si, sj = cell_player()
    reachable = reach_bfs(si, sj)

    open_cells = []
    rows, cols = len(maze), len(maze[0])
    for i in range(rows):
        for j in range(cols):
            if maze[i][j] == 0 and reachable[i][j]:
                x, y =center_cell(i, j)
                if (x-player_Pos[0])**2 + (y-player_Pos[1])**2 < (160**2):
                    continue
                open_cells.append((x, y))

    random.shuffle(open_cells)
   
    target = 3
    for (x, y) in open_cells[:target]:
        r = 0.35 + random.random()*0.65
        g = 0.35 + random.random()*0.65
        b = 0.35 + random.random()*0.65
        treasures.append({"x": x, "y": y, "z": 16, "r": r, "g": g, "b": b})

    #  2 special treasures
    now = glutGet(GLUT_ELAPSED_TIME) / 1000.0


    pos_key = cell_reachable_pick(reachable, min_dist2=260**2, avoid_xy=None)
    pos_big = cell_reachable_pick(reachable, min_dist2=260**2, avoid_xy=pos_key)

    if pos_key:
        treasures.append({"x": pos_key[0], "y": pos_key[1], "z": 18,
                          "type": "KEY", "expire": now + special_treasure_TTL })

    if pos_big:
        treasures.append({"x": pos_big[0], "y": pos_big[1], "z": 18,
                          "type": "BIG", "expire": now + special_treasure_TTL })
def draw_treasure():
    
    now = glutGet(GLUT_ELAPSED_TIME) / 1000.0
    pulse = 0.85 + 0.15 * math.sin(now * 6.0)

    for t in treasures:
        glPushMatrix()
        glTranslatef(t["x"], t["y"], t["z"])

        ttype = t.get("type", "NORMAL")

        if ttype == "KEY":
    
            glColor3f(1.0, 0.85, 0.0)          # gold
            glutSolidSphere(14.0 * pulse, 18, 18)
            glColor3f(0.15, 0.10, 0.00)        
            glutWireSphere(14.0 * pulse + 1.2, 10, 10)

        elif ttype == "BIG":
           
            glColor3f(1.0, 0.2, 1.0)           # magenta
            glutSolidSphere(20.0 * pulse, 18, 18)
            glColor3f(0.20, 0.05, 0.20)       
            glutWireSphere(20.0 * pulse + 1.4, 10, 10)

        else:
            glColor3f(t["r"], t["g"], t["b"])
            glutSolidSphere(16.0, 16, 16)

        glPopMatrix()

def treasure_collect():
    global treasures, SCORE, LIFE
    keep = []
    r2 = (pick_treasure_r+ p_rad)**2

    for t in treasures:
        if (t["x"]-player_Pos[0])**2 + (t["y"]-player_Pos[1])**2 <= r2:
            ttype = t.get("type", "NORMAL")
            if ttype == "KEY":
                SCORE += score_key
                event_Log(f"Picked KEY! +{score_key} SCORE -> {SCORE}. Doors OPEN.")
                door_open_all()
            elif ttype == "BIG":
                SCORE += score_big
                LIFE += life_big_gain
                event_Log(f"Picked BIG! +{score_big} SCORE -> {SCORE}, LIFE +{life_big_gain} -> {LIFE}")
            else:
                SCORE += 5
                event_Log(f"Picked TREASURE! +5 SCORE -> {SCORE}")
        else:
            keep.append(t)

    treasures = keep

def reachable_exit_spawn():
    global exit_pos
    si, sj = cell_player()
    reachable = reach_bfs(si, sj)
    best = None
    bestd = -1
    rows, cols = len(maze), len(maze[0])
    for i in range(rows):
        for j in range(cols):
            if maze[i][j] == 0 and reachable[i][j]:
                x, y =center_cell(i, j)
                d = (x-player_Pos[0])**2 + (y-player_Pos[1])**2
                if d > bestd:
                    bestd = d
                    best = (x, y)
    exit_pos= (best[0], best[1], 6) if best else (player_Pos[0]+60, player_Pos[1]+60, 6)

def draw_exit():
    if exit_pos is None:
        return

    x, y, z = exit_pos
    glPushMatrix()
    glTranslatef(x, y, z)

    # ---->> Base platform <<----
    glColor3f(0.10, 0.30, 0.18)
    glPushMatrix()
    glScalef(55, 55, 6)
    glutSolidCube(1.0)
    glPopMatrix()

    # ---->> Vertical pillars <<----
    glColor3f(*exit_Color)
    for px in (-24, 24):
        glPushMatrix()
        glTranslatef(px, 0, 35)
        glScalef(10, 10, 70)
        glutSolidCube(1.0)
        glPopMatrix()

    # ---->> Top bar <<----
    glPushMatrix()
    glTranslatef(0, 0, 72)
    glScalef(56, 10, 10)
    glutSolidCube(1.0)
    glPopMatrix()

    glPopMatrix()


def winning_check():
    global game_over, level_complete_t
    if exit_pos is None:
        return
    
    normal_left = sum(1 for t in treasures if t.get("type", "NORMAL") == "NORMAL")
    if normal_left > 0:
        return
    if (exit_pos[0]-player_Pos[0])**2 + (exit_pos[1]-player_Pos[1])**2 <= (r_exit
                                                                                  + p_rad)**2:
        game_over = True
        level_complete_t = level_update_com_t
        event_Log('LEVEL COMPLETE! Go next...')


# lasers_l

def react_line_clip(xmin, ymin, xmax, ymax, slope, b):
    pts = []

    if slope == 1:
        y = xmin + b
        if ymin <= y <= ymax: pts.append((xmin, y))
        y = xmax + b
        if ymin <= y <= ymax: pts.append((xmax, y))
        x = ymin - b
        if xmin <= x <= xmax: pts.append((x, ymin))
        x = ymax - b
        if xmin <= x <= xmax: pts.append((x, ymax))
    else:
        y = -xmin + b
        if ymin <= y <= ymax: pts.append((xmin, y))
        y = -xmax + b
        if ymin <= y <= ymax: pts.append((xmax, y))
        x = b - ymin
        if xmin <= x <= xmax: pts.append((x, ymin))
        x = b - ymax
        if xmin <= x <= xmax: pts.append((x, ymax))

    if len(pts) < 2:
        return None

    best = None
    bestd = -1
    for i in range(len(pts)):
        for j in range(i+1, len(pts)):
            dx = pts[i][0] - pts[j][0]
            dy = pts[i][1] - pts[j][1]
            d = dx*dx + dy*dy
            if d > bestd:
                bestd = d
                best = (pts[i], pts[j])

    (x1, y1), (x2, y2) = best
    return (x1, y1, x2, y2)

def segment_point_dist(px, py, x1, y1, x2, y2):
    vx = x2 - x1
    vy = y2 - y1
    wx = px - x1
    wy = py - y1
    vv = vx*vx + vy*vy
    if vv <= 1e-6:
        return wx*wx + wy*wy
    t = (wx*vx + wy*vy) / vv
    t = max(0.0, min(1.0, t))
    cx = x1 + t*vx
    cy = y1 + t*vy
    dx = px - cx
    dy = py - cy
    return dx*dx + dy*dy

def diagonal_laser_spawn():
    global lasers_l
    lasers_l = []

    xmin = x_maze_offset
    xmax = x_maze_offset+ width_maze
    ymin = y_maze_offset
    ymax = y_maze_offset+ height_maze

    total = max(5, 5 + min(4, Level // 2))

    n_pos = (total + 1) // 2
    n_neg = total - n_pos

    bmin_p = ymin - xmax
    bmax_p = ymax - xmin

    bmin_n = ymin + xmin
    bmax_n = ymax + xmax

    def add_laser_lines(slope, n, bmin, bmax):
        if n <= 0:
            return
        for i in range(n):
            t = (i + 0.5) / n
            b = bmin + t * (bmax - bmin)
            seg = react_line_clip(xmin, ymin, xmax, ymax, slope, b)
            if seg is None:
                continue
            x1, y1, x2, y2 = seg
            lasers_l.append({"x1": x1, "y1": y1, "x2": x2, "y2": y2})

    add_laser_lines(1,  n_pos, bmin_p, bmax_p)
    add_laser_lines(-1, n_neg, bmin_n, bmax_n)

    while len(lasers_l) < total:
        b = (bmin_p + bmax_p) * 0.5
        seg = react_line_clip(xmin, ymin, xmax, ymax, 1, b)
        if seg is None:
            break
        x1, y1, x2, y2 = seg
        lasers_l.append({"x1": x1, "y1": y1, "x2": x2, "y2": y2})

def draw_laser():
    if not visible_laser:
        return
    glLineWidth(4.0)
    glBegin(GL_LINES)
    glColor3f(*laser_Color)
    for L in lasers_l:
        glVertex3f(L["x1"], L["y1"], 12)
        glVertex3f(L["x2"], L["y2"], 12)
    glEnd()
    glLineWidth(1.0)

def damage_laser_check():
    global LIFE, damage_cd, game_over, cheat_mode

    if cheat_mode:
        return

    if not visible_laser or damage_cd > 0.0:
        return

    hit_r = p_rad + 6
    hr2 = hit_r * hit_r

    for L in lasers_l:
        if segment_point_dist(player_Pos[0], player_Pos[1], L["x1"], L["y1"], L["x2"], L["y2"]) <= hr2:
            LIFE -= 1
            damage_cd = Damage_coold
            event_Log(f"Laser HIT! LIFE -> {LIFE}")
            if LIFE <= 0:
                game_over = True
                event_Log('GAME OVER (laser)')
            return
def apply_laser_difficulty_for_level():
    global laser_ON_time, laser_OFF_time
    global visible_laser, blink_laser_time

    on_t  = base_laser_ON_Time  - laser_dec_Per_level * (Level - 1)
    off_t = base_laser_OFF_Time - laser_dec_Per_level * (Level - 1)

    laser_ON_time  = max(LASER_MIN_TIME, on_t)
    laser_OFF_time = max(LASER_MIN_TIME, off_t)

    # keep your Level-start delay behavior (laser starts hidden)
    visible_laser = False
    blink_laser_time = laser_start_Delay

    event_Log(f"[LASER] Level {Level} timing: ON={laser_ON_time:.2f}s OFF={laser_OFF_time:.2f}s")



# Police BFS 

def new_neighbor(i, j):
    for di, dj in [(1,0),(-1,0),(0,1),(0,-1)]:
        ni, nj = i+di, j+dj
        if 0 <= ni < len(maze) and 0 <= nj < len(maze[0]) and maze[ni][nj] == 0:
            yield ni, nj

def next_step_bfs(start_i, start_j, goal_i, goal_j):
    if (start_i, start_j) == (goal_i, goal_j):
        return None

    rows, cols = len(maze), len(maze[0])
    prev = [[None]*cols for _ in range(rows)]
    q = deque([(start_i, start_j)])
    prev[start_i][start_j] = (-1, -1)

    while q:
        i, j = q.popleft()
        if (i, j) == (goal_i, goal_j):
            break
        for ni, nj in new_neighbor(i, j):
            if prev[ni][nj] is None:
                prev[ni][nj] = (i, j)
                q.append((ni, nj))

    if prev[goal_i][goal_j] is None:
        return None

    cur = (goal_i, goal_j)
    while True:
        pi, pj = prev[cur[0]][cur[1]]
        if (pi, pj) == (start_i, start_j):
            return cur
        cur = (pi, pj)

def target_police_count():
    return min(8, police_count_s + (Level//2))

def free_random_cell_exclude(exclude_cells, reachable=None, min_player_dist2=None):
    rows, cols = len(maze), len(maze[0])
    cells = []
    for i in range(rows):
        for j in range(cols):
            if maze[i][j] != 0:
                continue
            if reachable is not None and not reachable[i][j]:
                continue
            if (i, j) in exclude_cells:
                continue
            if min_player_dist2 is not None:
                x, y =center_cell(i, j)
                d2 = (x-player_Pos[0])**2 + (y-player_Pos[1])**2
                if d2 < min_player_dist2:
                    continue
            cells.append((i, j))
    if not cells:
        return None
    return random.choice(cells)

def police_spawn():
    global police_list
    police_list = []

    si, sj = cell_player()
    reachable = reach_bfs(si, sj)

    ex = cell_exit()
    exclude = set()
    exclude.add(cell_player())

    if ex is not None:
        exclude.add(ex)

    base = speed_police + speed_police_pl*max(0, Level-1)

    n = target_police_count()
    for _ in range(n):
        cell = free_random_cell_exclude(exclude_cells=exclude, reachable=reachable, min_player_dist2=(260**2))
        if cell is None:
            cell = free_random_cell_exclude(exclude_cells=exclude, reachable=reachable, min_player_dist2=None)
        if cell is None:
            cell = free_random_cell_exclude(exclude_cells=exclude, reachable=None, min_player_dist2=None)
        if cell is None:
            continue

        i, j = cell
        x, y =center_cell(i, j)
        police_list.append({
            "x": x, "y": y,
            "cell_i": i, "cell_j": j,
            "target_i": i, "target_j": j,
            "prev_i": i, "prev_j": j,
            "speed": base * 0.7
        })

def next_cell_pick_police(p):
    if Level < start_chase_level:
        chase_prob = 0.0
    else:
        chase_prob = min(
            max_chase_prob,
            start_chase_prob + chase_prob_step * (Level - start_chase_level)
        )

    if random.random() < chase_prob:
        si, sj = p["cell_i"], p["cell_j"]
        gi, gj = cell_player()
        step = next_step_bfs(si, sj, gi, gj)
        if step is not None:
            return step

    opts = list(new_neighbor(p["cell_i"], p["cell_j"]))
    if not opts:
        return p["cell_i"], p["cell_j"]

    if len(opts) > 1:
        back = (p.get("prev_i", p["cell_i"]), p.get("prev_j", p["cell_j"]))
        opts2 = [c for c in opts if c != back]
        if opts2:
            opts = opts2

    return random.choice(opts)

def police_respawn_not_exit(p):
    si, sj = cell_player()
    reachable = reach_bfs(si, sj)

    ex = cell_exit()
    exclude = {cell_player()}
    if ex is not None:
        exclude.add(ex)

    cell = free_random_cell_exclude(exclude_cells=exclude, reachable=reachable, min_player_dist2=(200**2))
    if cell is None:
        cell = free_random_cell_exclude(exclude_cells=exclude, reachable=reachable, min_player_dist2=None)
    if cell is None:
        cell = free_random_cell_exclude(exclude_cells=exclude, reachable=None, min_player_dist2=None)
    if cell is None:
        return

    i, j = cell
    if ex is not None and (i, j) == ex:
        return

    x, y =center_cell(i, j)
    p["x"], p["y"] = x, y
    p["cell_i"], p["cell_j"] = i, j
    p["prev_i"], p["prev_j"] = i, j
    p["target_i"], p["target_j"] = i, j

def police_update(dt):
    global LIFE, damage_cd, game_over

    base = speed_police + speed_police_pl*max(0, Level-1)

    for p in police_list:
        target_speed = base * max_police_mul
        if p["speed"] < target_speed:
            p["speed"] = min(target_speed, p["speed"] + accel_police*dt)

        if (p["cell_i"], p["cell_j"]) == (p["target_i"], p["target_j"]):
            ni, nj = next_cell_pick_police(p)
            p["target_i"], p["target_j"] = ni, nj

        tx, ty =center_cell(p["target_i"], p["target_j"])
        dx = tx - p["x"]
        dy = ty - p["y"]
        d2 = dx*dx + dy*dy

        if d2 > 1e-6:
            d = math.sqrt(d2)
            ux, uy = dx/d, dy/d
            step = p["speed"] * dt * 60.0

            if step >= d:
                p["x"], p["y"] = tx, ty
                p["prev_i"], p["prev_j"] = p["cell_i"], p["cell_j"]
                p["cell_i"], p["cell_j"] = p["target_i"], p["target_j"]
            else:
                p["x"] += ux * step
                p["y"] += uy * step

        catch_r2 = (p_rad + 16)**2
        if ((p["x"]-player_Pos[0])**2 + (p["y"]-player_Pos[1])**2) <= catch_r2:
            if damage_cd <= 0.0 and (not cheat_mode):
                LIFE -= 1
                damage_cd = Damage_coold
                police_respawn_not_exit(p)
                event_Log(f"Police CAUGHT you! LIFE -> {LIFE}")
                if LIFE <= 0:
                    game_over = True
                    event_Log('GAME OVER (police)')

def draw_police():
    for p in police_list:
        glPushMatrix()
        glTranslatef(p["x"], p["y"], 0)
        glRotatef(-90, 0, 0, 1)

        glPushMatrix()
        glColor3f(1.0, 1.0, 0.6)
        glTranslatef(0, 0, 70)
        glutSolidSphere(10, 16, 16)
        glPopMatrix()

        glPushMatrix()
        glColor3f(1.0, 1.0, 0.6)
        glTranslatef(0, 0, 65)
        glRotatef(-90, 1, 0, 0)
        gluCylinder(gluNewQuadric(), 4, 4, 5, 10, 2)
        glPopMatrix()

        glPushMatrix()
        glTranslatef(0, 0, 45)
        glColor3f(0.0, 0.0, 0.3)
        glScalef(20, 12, 30)
        glutSolidCube(1.0)
        glPopMatrix()

        glPushMatrix()
        glTranslatef(0, 5.5, 50)
        glColor3f(0.1, 0.1, 0.4)
        glScalef(18, 1.4, 10)
        glutSolidCube(1.0)
        glPopMatrix()

        glPushMatrix()
        glTranslatef(0, 0, 34)
        glColor3f(0.0, 0.0, 0.0)
        glScalef(22, 13, 3)
        glutSolidCube(1.0)
        glPopMatrix()

        glColor3f(0.0, 0.0, 0.3)
        for side in [12, -12]:
            glPushMatrix()
            glTranslatef(side, 0, 45)
            glScalef(4, 4, 20)
            glutSolidCube(1.0)
            glPopMatrix()

        glColor3f(1.0, 1.0, 0.6)
        for side in [12, -12]:
            glPushMatrix()
            glTranslatef(side, 0, 34)
            glutSolidSphere(2.3, 12, 12)
            glPopMatrix()

        glColor3f(0.0, 0.4, 0.0)
        for side in [7, -7]:
            glPushMatrix()
            glTranslatef(side, 0, 15)
            glScalef(6, 6, 30)
            glutSolidCube(1.0)
            glPopMatrix()

        glColor3f(0.0, 0.0, 0.0)
        for side in [7, -7]:
            glPushMatrix()
            glTranslatef(side, 3.0, 2)
            glScalef(7, 10, 4)
            glutSolidCube(1.0)
            glPopMatrix()

        glPopMatrix()


# ===>> Level flow (start / next / reset) <<===
# Level control
def level_start():
    global level_banner_t, visible_laser, blink_laser_time
    global got_key, door_opened

    event_Log(f"=== START LEVEL {Level} ===")

    level_banner_t = level_update_t
    got_key= False
    door_opened = set()

    visible_laser = False
    blink_laser_time = laser_start_Delay
    apply_laser_difficulty_for_level()

    big_treasure_spawn()
    reachable_exit_spawn()
    diagonal_laser_spawn()
    police_spawn()
    
def level_next():
    global Level, game_over, level_complete_t, damage_cd, deg_of_heading, level_zoom ,direction_of_player
    event_Log(f"Advancing to LEVEL {Level+1}")
    Level += 1
    game_over = False
    level_complete_t = 0.0
    damage_cd = 0.0
    deg_of_heading= 90.0
    direction_of_player = deg_of_heading
    level_zoom = 1.0

    maze_level_apply()
    level_start()
    

def reset_game():
    global LIFE, SCORE, Level, game_over, damage_cd
    global direction_of_player
    global view_first_person, view_top, deg_of_heading    
    global theta_cam, phi_cam, radius_cam, level_zoom
    
    direction_of_player = deg_of_heading

    event_Log("RESET GAME")
    
    LIFE = 5
    SCORE = 0
    Level = 1
    game_over = False
    damage_cd = 0.0
    
    view_first_person = False
    view_top = False

    theta_cam = 180.0
    phi_cam = 60.0
    radius_cam = 170.0
    level_zoom = 1.0

   
    deg_of_heading= 90.0
    direction_of_player = deg_of_heading
    maze_level_apply()
    level_start()

# ===>>Input handlers (WASD, views, cheat)  Functions  <<===
def keyboardListener(key, x, y):
    global view_first_person, view_top, level_zoom
    global deg_of_heading, cheat_mode

    if key == b'\x1b':
        glutLeaveMainLoop()
        return

    if key in (b't', b'T'):
        view_top = True
        view_first_person = False
        event_Log('View: TOP (T)')
        return

    if key in (b'z', b'Z'):
        view_top = False
        view_first_person = False
        level_zoom = 2.0 if level_zoom == 1.0 else 1.0
        event_Log(f"View: THIRD (Z) | zoom={level_zoom:.1f}x")
        return
 


    if key in (b'v', b'V'):
        view_top = False
        view_first_person = not view_first_person
        event_Log('View: FIRST-PERSON (V)' if view_first_person else 'View: THIRD-PERSON (V)')
        return

    if key in (b'r', b'R'):
        reset_game()
        event_Log('Game reset (R)')
        return

    if key in (b'c', b'C'):
        cheat_mode = not cheat_mode
        event_Log('Cheat: ON' if cheat_mode else 'Cheat: OFF')
        return

    if game_over and LIFE <= 0:
        return

    spd = speed_player * (cheat_speed_mul if cheat_mode else 1.0)

    if view_top:
        dx = dy = 0.0
        if   key in (b'w', b'W'): dy = spd
        elif key in (b's', b'S'): dy = -spd
        elif key in (b'a', b'A'): dx = -spd
        elif key in (b'd', b'D'): dx = spd

        if dx != 0.0 or dy != 0.0:
            moved = player_world_move(dx, dy)
            if moved:
                update_heading_from_move(dx, dy)

    elif view_first_person:
        fx, fy = direction_from_ang_deg(deg_of_heading)
        rx, ry = fy, -fx

        if   key in   (b'w', b'W'): player_world_move(fx * spd, fy * spd)
        elif key in (b's', b'S'): player_world_move(-fx * spd, -fy * spd)
        elif key in (b'a', b'A'): player_world_move(-rx * spd, -ry * spd)
        elif key in (b'd', b'D'): player_world_move(rx * spd, ry * spd)
        elif key in (b'q', b'Q'): deg_of_heading= (deg_of_heading+ 6) % 360
        elif key in (b'e', b'E'): deg_of_heading= (deg_of_heading- 6) % 360

    else:
        fx, fy = xy_cam_forward[0], xy_cam_forward[1]
        rx, ry = xy_cam_right[0], xy_cam_right[1]

        dx = dy = 0.0
        if   key in (b'w', b'W'): dx, dy = fx * spd, fy * spd
        elif key in (b's', b'S'): dx, dy = -fx * spd, -fy * spd
        elif key in (b'a', b'A'): dx, dy = -rx * spd, -ry * spd
        elif key in (b'd', b'D'): dx, dy = rx * spd, ry * spd
        elif key in (b'q', b'Q'): deg_of_heading= (deg_of_heading+ 6) % 360
        elif key in (b'e', b'E'): deg_of_heading= (deg_of_heading- 6) % 360

        if dx != 0.0 or dy != 0.0:
            moved = player_world_move(dx, dy)
            if moved:
                update_heading_from_move(dx, dy)

    treasure_collect()
    winning_check()

def specialKeyListener(key, x, y):
    global theta_cam, phi_cam
    if view_top or view_first_person:
        return

    if key == GLUT_KEY_LEFT:
        theta_cam = (theta_cam + 4.0) % 360.0
    elif key == GLUT_KEY_RIGHT:
        theta_cam = (theta_cam - 4.0) % 360.0
    elif key == GLUT_KEY_UP:
        phi_cam = max(10.0, min(70.0, phi_cam + 2.0))
    elif key == GLUT_KEY_DOWN:
        phi_cam = max(10.0, min(70.0, phi_cam - 2.0))

def mouseListener(button, state, mx, my):
    global minimap_ON, mouse_last_toggle

    if state != GLUT_DOWN:
        return

    # ----->> use it for small cooldown to avoid double-toggle
    t = glutGet(GLUT_ELAPSED_TIME) / 1000.0
    if t - mouse_last_toggle < MOUSE_TOGGLE_COOLDOWN:
        return

    # ------->> Right-click toggles minimap
    if button == GLUT_LEFT_BUTTON:
        minimap_ON = not minimap_ON
        mouse_last_toggle = t
        event_Log("Minimap: ON" if minimap_ON else "Minimap: OFF")
        return
    
# ===>> HUD + rendering loop <<===
def display_hud():
    if view_top:
        mode = "TOP View (T)"
    elif view_first_person:
        mode = "FIRST View (V)"
    else:
        mode = "THIRD View (Z)"

    glColor3f(0.2, 0.9, 1.0)
    draw_text(20, 770, "Treasure Heist 3D: Maze Escape")

    glColor3f(1.0, 1.0, 1.0)
    draw_text(20, 740, f"Mode: {mode} | Life: {LIFE} | SCORE: {SCORE} | Level: {Level}")

    glColor3f(0.8, 1.0, 0.2)
    normal_left = sum(1 for tr in treasures if tr.get("type", "NORMAL") == "NORMAL")
    draw_text(20, 710, f"Treasures LEFT: {normal_left} | collect ALL then EXIT")

    glColor3f(0.7, 0.9, 0.7)
    draw_text(20, 680, "Move: W S A D | Rotate: Q E | Arrow Keys | T top | Z third | V first | R restart | Left Click Minimap")

    if visible_laser:
        glColor3f(0.0, 1.0, 0.0)   # -------->>>ON green
        laser_state = "ON"
    else:
        glColor3f(1.0, 0.0, 0.0)   # ------->>>OFF red
        laser_state = "OFF"

    draw_text(20, 660, f"Laser: {laser_state} | ON={laser_ON_time:.2f}s OFF={laser_OFF_time:.2f}s")

    if cheat_mode:
        glColor3f(1.0, 1.0, 0.0)
        draw_text(20, 640, "CHEAT MODE: INVINCIBLE + SPEED BOOST")

    #------>> BIG countdown
    now = glutGet(GLUT_ELAPSED_TIME) / 1000.0
    for tt in treasures:
        if tt.get("type") == "BIG":
            remain = max(0.0, tt["expire"] - now)
            glColor3f(1.0, 0.6, 1.0)
            draw_text(20, 615, f"BIG POINT disappears in: {remain:.1f}s")
            break

def display():
    global direction_of_player
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

    setupCamera()

    draw_floor_checker()
    draw_maze()
    draw_exit()
    draw_laser()
    draw_treasure()
    draw_police()

    direction_of_player = (deg_of_heading+ 90.0) % 360.0
    draw_player()

    
    glDisable(GL_DEPTH_TEST)
    display_hud()
    draw_minimap()
    glEnable(GL_DEPTH_TEST)

    
    glDisable(GL_DEPTH_TEST)
    if level_banner_t > 0.0:

        draw_center_text(f"LEVEL {Level}", 435, GLUT_BITMAP_TIMES_ROMAN_24)

    if game_over and level_complete_t > 0.0:
        draw_center_text("LEVEL COMPLETE!", 415, GLUT_BITMAP_TIMES_ROMAN_24)

    if game_over and LIFE <= 0:
        draw_center_text("GAME OVER! Press R to Restart the Game", 410, GLUT_BITMAP_TIMES_ROMAN_24)

    glEnable(GL_DEPTH_TEST)
    glutSwapBuffers()

# ========>>> Main update loop (timers, blink, AI, damage) <<=======
def idle():
    global time_last
    global damage_cd
    global visible_laser, blink_laser_time
    global level_banner_t, level_complete_t

    t = glutGet(GLUT_ELAPSED_TIME) / 1000.0
    special_treasure_update(t)

    dt = t - time_last
    time_last = t


    prev_laser = visible_laser

    if damage_cd > 0.0:
        damage_cd -= dt

    if level_banner_t > 0.0:
        level_banner_t -= dt

    #----------->>laser blink
    if not game_over:
        blink_laser_time =  blink_laser_time - dt

        if visible_laser and blink_laser_time <= 0.0:
            visible_laser = False
            blink_laser_time = laser_OFF_time

        elif (not visible_laser) and blink_laser_time <= 0.0:
            visible_laser = True
            blink_laser_time = laser_ON_time
    else:
       
        visible_laser = False
        blink_laser_time = laser_OFF_time  # ------>>>keep stable OFF state

    # --------->> terminal log when laser toggles
    if prev_laser != visible_laser:
        event_Log('Laser: ON' if visible_laser else 'Laser: OFF')

    if not game_over:
        police_update(dt)
        damage_laser_check()

    if game_over and level_complete_t > 0.0:
        level_complete_t -= dt
        if level_complete_t <= 0.0:
            level_next()

    glutPostRedisplay()

# === >> GLUT init / main << ===
def init():
    glClearColor(*sky, 1.0)
    init_3d()
    reset_game()

def reshape(width, height):
    global WIN_W, WIN_H
    if height == 0:
        height = 1
    WIN_W, WIN_H = width, height
    glViewport(0, 0, width, height)

def main():
    global time_last

    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WIN_W, WIN_H)
    glutInitWindowPosition(80, 60)
    glutCreateWindow(b" Treasure Heist 3D: Maze Escape")

    init()
    time_last = glutGet(GLUT_ELAPSED_TIME) / 1000.0

    glutDisplayFunc(display)
    glutIdleFunc(idle)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutReshapeFunc(reshape)

    glutMainLoop()

if __name__ == "__main__":
    main()