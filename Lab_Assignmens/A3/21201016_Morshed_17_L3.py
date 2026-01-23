
#----------------------->>>>>> Bullet Frenzy  <<<<<<<-------------------------
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

import math
import random


WIN_WIDTH, WIN_HEIGHT = 980 , 800
LENGTH_GRID = 480
TILES = 60

#Field of view
fovY = 97.0

WALL_HEIGHT = 115
MARGIN = 54

#---> State
LIFE = 5
SCORE = 0
MISSED = 0


lie_down_player = False
game_OVER = False


#---> Player
p_X, p_Y = 0.0, 0.0
P_SCALE = 0.37
LENGTH_OF_GUN = 60
gun_ANGLE = 0.0

bullets_lst = []
SPEED_OF_BULLET = 31.0
SIZE_OF_BULLET = 7
MAX_BULLET_MISSES = 10

# --->Enemies
enemies_lst = []
ENEMY_HIT_R = 42
PLAYER_HIT_R = 37

EN_Z = 26
EN_COUNTS = 5
EN_SPEED = 0.18
EN_OUT_R = 25
EN_IN_R  = 12

#---->>Cheat
CHEAT_MODE = False
CHEAT_V = False
CHEAT_LIM_FIRE = 0.0

CHEAT_RANGE_MAX     = 900.0
CHEAT_SPEED_OF_BULLET  = 62.0
CHEAT_INTERVAL_OF_FIRE = 0.20
CHEAT_ERROR_WIDTH     = 15.0

MAX_CHEAT_BULLETS   = 10

LOCK_VIEW_ANGLE_FP = 0.0    
first_PERSON = False

PREV_Life   = None
PREV_Miss   = None

c_Radius = 720.0
c_Theta = 180.0
c_Z = 301.0
camera_F = 168.0




# used for--->>frame rate independence
last_TIME = 0.0

#---------->> UTILITY <<----------

def clamp_method(val, low, high):
    return max(low, min(high, val))

def degree_to_rad(d):
     radius = d * math.pi / 180.0
     return radius

def spawn_Pointing_randomly():
    return (
        random.uniform(-LENGTH_GRID + MARGIN, LENGTH_GRID - MARGIN),
        
        random.uniform(-LENGTH_GRID + MARGIN, LENGTH_GRID - MARGIN),
    )

def inside_Playable_bounds(X, Y):
    x_bounds = -LENGTH_GRID + MARGIN <= X <= LENGTH_GRID - MARGIN
    y_bounds  = -LENGTH_GRID + MARGIN <= Y <= LENGTH_GRID - MARGIN

    return x_bounds and y_bounds

def direction_FROM_angle_deg(angle):
    radians = degree_to_rad(angle)

    dx = -math.sin(radians)
    dy =  math.cos(radians)

    return dx, dy # for local +Y forward
  


#-------->>> Terminal Feedback Helpers Funtions <<<--------------
def bullet_fire_FEEDBACK():
    print(f"Player Bullet Fired!")

def life_change_FEEDBACK():
    global PREV_Life

    if LIFE != PREV_Life or PREV_Life is None :
        print("Remaining Player Life:", LIFE)
        PREV_Life = LIFE

def miss_change_FEEDBACK():
    global PREV_Miss

    if  MISSED != PREV_Miss or PREV_Miss is None :

        print(f"Bullet MISSED: {MISSED}")
        PREV_Miss = MISSED


# ============================================================
# Reset / Game Over
# ============================================================
def game_RESET():
    global LIFE, SCORE, MISSED, game_OVER, lie_down_player
    global first_PERSON, c_Theta, c_Radius, c_Z
    global last_TIME, PREV_Life, PREV_Miss, LOCK_VIEW_ANGLE_FP
    global p_X, p_Y, gun_ANGLE, bullets_lst
    global enemies_lst, CHEAT_MODE, CHEAT_V, CHEAT_LIM_FIRE

    LIFE = 5
    SCORE = 0
    MISSED = 0
    game_OVER = False
    lie_down_player = False

    bullets_lst = []
    p_X, p_Y = 0.0, 0.0
    gun_ANGLE = 0.0

    CHEAT_MODE = False
    CHEAT_V = False
    CHEAT_LIM_FIRE = 0.0

    LOCK_VIEW_ANGLE_FP = 0.0

    first_PERSON = False
    c_Theta  = 180.0
    c_Radius = 720.0
    c_Z      = 301.0
    

    last_TIME = glutGet(GLUT_ELAPSED_TIME)  /  1000.0 # I use this fn for calculate elapsed time since the program started

    enemies_lst = []
    for i in range(EN_COUNTS):
        eX, eY = spawn_Pointing_randomly()

        phase = random.uniform(0, 2 *math.pi)
        enemies_lst.append({"x": eX, "y": eY, "phase": phase})

    # ------> reset feedback trackers
    PREV_Miss = None
    PREV_Life = None
    life_change_FEEDBACK()

def trigger_TO_gameOver():
    global game_OVER, lie_down_player

    game_OVER = True
    lie_down_player = True

def draw_Text(x, y, texts, font= GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)

    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()

    gluOrtho2D(0, WIN_WIDTH, 0, WIN_HEIGHT)
    
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glRasterPos2f(x, y)

    for char in texts:
        glutBitmapCharacter(font, ord(char))

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

   
def fire_Bullet_fn(forced_angle=None, speed=None):

    global bullets_lst
    if game_OVER:
        return

    if forced_angle is None:
        angle = gun_ANGLE
    else:
        angle = forced_angle

    # --->>> It MUST MATCH draw_Player() values
    
    BODY_DOWN = 30
    BODY_HEIGHT = 72
    LEG_lenght = 54
    BASE_Z = LEG_lenght + 2
    

    handZ       = BODY_HEIGHT * 0.64 + 6
    hand_startY = BODY_DOWN * 0.10

    gunZ       = handZ        +  6.0
    gun_startY = hand_startY  +  4.0

    tip_Local_Y = gun_startY + LENGTH_OF_GUN
    tip_Local_Z = gunZ

    tip_Y = tip_Local_Y * P_SCALE
    tip_Z = tip_Local_Z * P_SCALE

    fX, fY = direction_FROM_angle_deg(angle)

    sX = p_X + fX * tip_Y
    sY = p_Y + fY * tip_Y
    sZ = BASE_Z + tip_Z

    bullet = {
        "x": sX, "y": sY, "z": sZ,
        "angle": angle,
        "speed": SPEED_OF_BULLET if speed is None else speed
    }
    bullets_lst.append(bullet)

    bullet_fire_FEEDBACK()

def draw_Checkboard_floor():
    start_LB = -LENGTH_GRID
    end_RT = LENGTH_GRID

    glBegin(GL_QUADS)
    rows = 0
    for Y in range(start_LB, end_RT, TILES):
        column = 0
        for X in range(start_LB, end_RT, TILES):

            if (rows + column) % 2  != 0:
                glColor3f(0.7, 0.5, 0.94)
            else:
                glColor3f(1.0, 1.0, 1.0)

            glVertex3f(X, Y, 0)
            glVertex3f(X + TILES, Y, 0)
            glVertex3f(X + TILES, Y + TILES, 0)
            glVertex3f(X, Y + TILES, 0)

            column = column + 1
        rows += 1

    glEnd()

def draw_Boundaries_fn():
    glBegin(GL_QUADS)

    glColor3f(0, 0, 1)  # ----> Left Blue
    glVertex3f(-LENGTH_GRID, -LENGTH_GRID, 0)
    glVertex3f(-LENGTH_GRID,  LENGTH_GRID, 0)
    glVertex3f(-LENGTH_GRID,  LENGTH_GRID, WALL_HEIGHT)
    glVertex3f(-LENGTH_GRID, -LENGTH_GRID, WALL_HEIGHT)

    glColor3f(0, 1, 0)  # ---> Right Green
    glVertex3f(LENGTH_GRID, -LENGTH_GRID, 0)
    glVertex3f(LENGTH_GRID,  LENGTH_GRID, 0)
    glVertex3f(LENGTH_GRID,  LENGTH_GRID, WALL_HEIGHT)
    glVertex3f(LENGTH_GRID, -LENGTH_GRID, WALL_HEIGHT)

    glColor3f(0, 1, 1)  #---->Far Cyan
    glVertex3f(-LENGTH_GRID, LENGTH_GRID, 0)
    glVertex3f( LENGTH_GRID, LENGTH_GRID, 0)
    glVertex3f( LENGTH_GRID, LENGTH_GRID, WALL_HEIGHT)
    glVertex3f(-LENGTH_GRID, LENGTH_GRID, WALL_HEIGHT)

    glColor3f(1, 1, 1)  # ---> Near White
    glVertex3f(-LENGTH_GRID, -LENGTH_GRID, 0)
    glVertex3f( LENGTH_GRID, -LENGTH_GRID, 0)
    glVertex3f( LENGTH_GRID, -LENGTH_GRID, WALL_HEIGHT)
    glVertex3f(-LENGTH_GRID, -LENGTH_GRID, WALL_HEIGHT)

    glEnd()

def draw_Player():
    global p_X, p_Y, P_SCALE, LENGTH_OF_GUN, gun_ANGLE, lie_down_player

    Quad = gluNewQuadric() # I use it for to draw curve shpes

    BODY_WIDTH, BODY_DOWN, BODY_HEIGHT     = 64, 30, 72
    C_WIDTH, C_DOWN, C_HEIGHT  = 64, 30, 28

    HEAD_R = 18

    LEG_lenght = 54
    LEG_r0  = 10
    LEG_r1  = 6
    LEG_x   = 14


    HAND_r0  = 13.0
    HAND_r1  = 6.0
    HAND_length = 48.0


    GUN_r0 = 13.0
    GUN_r1 = 2.4
    BASE_Z = LEG_lenght + 2

    glPushMatrix()
    glTranslatef(p_X, p_Y, BASE_Z)
    glScalef(P_SCALE, P_SCALE, P_SCALE)

    if lie_down_player:
        glRotatef(90, 1, 0, 0)

    glRotatef(gun_ANGLE, 0, 0, 1)

    # ---->> LEGS (blue Cylinders)
    for sX in (-LEG_x, LEG_x):
        glColor3f(0.0, 0.0, 1.0)
        glPushMatrix()

        glTranslatef(sX, 0, 0)
        glRotatef(180, 1, 0, 0)  
        gluCylinder(Quad, LEG_r0, LEG_r1, LEG_lenght, 18, 18)

        glPopMatrix()

     # ---->> BODY (Cuboid) 
    glPushMatrix()

    glColor3f(0.35, 0.45, 0.25)
    glTranslatef(0, 0, BODY_HEIGHT/2 + 6)
    glScalef(BODY_WIDTH/50, BODY_DOWN/50, BODY_HEIGHT/50)
    glutSolidCube(50)

    glPopMatrix()

    glPushMatrix()
    glColor3f(0.35, 0.45, 0.25)
    glTranslatef(0, 0, BODY_HEIGHT - C_HEIGHT/2 + 6)
    glScalef(C_WIDTH/50.0, C_DOWN/50.0, C_HEIGHT/50.0)
    glutSolidCube(50)
    glPopMatrix()


    # ----> HEAD (Black sphere)
    glPushMatrix()

    glColor3f(0.0, 0.0, 0.0)
    glTranslatef(0, 0, BODY_HEIGHT + HEAD_R)
    gluSphere(Quad, HEAD_R, 18, 18)

    glPopMatrix()

    # -----> HANDS + GUN 

    handZ        = BODY_HEIGHT * 0.64 + 6
    hand_startY  = BODY_DOWN * 0.10
    hand_x       = BODY_WIDTH * 0.29

    glColor3f(0.95, 0.88, 0.77)

    glPushMatrix()

    glTranslatef(-hand_x, hand_startY, handZ)
    glRotatef(-90, 1, 0, 0) 
    gluCylinder(Quad, HAND_r0, HAND_r1, HAND_length, 16, 16)

    glPopMatrix()

    glPushMatrix()
    glTranslatef(hand_x, hand_startY, handZ)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(Quad, HAND_r0, HAND_r1, HAND_length, 16, 16)
    glPopMatrix()

    # ---> gun 
    gunZ       = handZ + 6.0
    gun_startY = hand_startY + 4.0

    glPushMatrix()
    glColor3f(0.8, 0.8, 0.8)
    glTranslatef(0, gun_startY, gunZ)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(Quad, GUN_r0, GUN_r1, LENGTH_OF_GUN, 20, 20)
    glPopMatrix()

    glPopMatrix()

def draw_Enemy(en):
    Quad = gluNewQuadric()

    glPushMatrix()
    glTranslatef(en["x"], en["y"], EN_Z)

    PULSE_offset = 0.18 *  math.sin(en["phase"])
    PULSE = 1.0 + PULSE_offset

    glScalef(PULSE, PULSE, PULSE)
    glColor3f(1.0, 0.0, 0.0)
    gluSphere(Quad, EN_OUT_R, 25, 25)
    
    head_R = EN_OUT_R * 0.55
    glPushMatrix()

    glTranslatef(0.0, 0.0, EN_OUT_R * 0.85)
    glColor3f(0.0, 0.0, 0.0)
    gluSphere(Quad, head_R, 25, 25)

    glPopMatrix()

    glPopMatrix()

def draw_Bullets(bl):
    glPushMatrix()

    glTranslatef(bl["x"], bl["y"], bl["z"])
    glColor3f(1.0, 1.0, 0.0)
    glutSolidCube(SIZE_OF_BULLET)

    glPopMatrix()

def camera_Setup():

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, WIN_WIDTH / float(WIN_HEIGHT), 0.5, 2500)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    # ----> 3rd Person
    if not first_PERSON:

        radians = degree_to_rad(c_Theta)

        c_X = c_Radius * math.sin(radians)
        c_Y = c_Radius * math.cos(radians) + camera_F
        cz = c_Z

        gluLookAt(c_X, c_Y, cz,
                  0, 250, 0,
                  0, 0, 1)
        return

    # ------------------>>> 1st person <<<--------------------
    global LOCK_VIEW_ANGLE_FP

    BODY_DOWN  = 32
    BODY_HEIGHT  = 72
    LEG_lenght = 54
    BASE_Z  = LEG_lenght + 2

    HEAD_CENTER_LOCAL_Z = BODY_HEIGHT + 18
    HEAD_WORLD_Z        = BASE_Z + (HEAD_CENTER_LOCAL_Z * P_SCALE)
    fX, fY = direction_FROM_angle_deg(gun_ANGLE)

    # ----->> CHEAT + FP + V (OFF) 
    if CHEAT_MODE and (not CHEAT_V):
        vX, vY = direction_FROM_angle_deg(LOCK_VIEW_ANGLE_FP)
        Up   = 10.0
        Back = 18.0
        Look_view = 650

        c_X = p_X - vX * Back
        c_Y = p_Y - vY * Back
        cz = HEAD_WORLD_Z + Up

        tX = c_X + vX * Look_view
        tY = c_Y + vY * Look_view
        tZ = cz - 2.0

        gluLookAt(c_X, c_Y, cz,
                  tX, tY, tZ,
                  0, 0, 1)
        return

    # ----> Normal FP OR cheat V(ON)

    handZ       = BODY_HEIGHT * 0.64 + 4
    hand_startY = BODY_DOWN * 0.10

    gunZ        = handZ + 6.0
    gun_startY  = hand_startY + 4.0

    tip_Local_Y = gun_startY + LENGTH_OF_GUN
    tip_Local_Z = gunZ

    gX = p_X + fX * (tip_Local_Y * P_SCALE)
    gY = p_Y + fY * (tip_Local_Y * P_SCALE)
    gZ = BASE_Z   + (tip_Local_Z * P_SCALE)

    
    if CHEAT_V and CHEAT_MODE:
        back_N = 12.0
        down_N = -4.0

    else:
        back_N = 18.0
        down_N = -8.0

    c_X = gX - fX * back_N
    c_Y = gY - fY * back_N
    cz = gZ - down_N

    look_at = 520
    tX = gX + fX * look_at
    tY = gY + fY * look_at
    tZ = gZ - 10.0

    gluLookAt(c_X, c_Y, cz,
              tX, tY, tZ,
              0, 0, 1)

# ----------->>> Update Functions<<<----------------
def update_bullets(dt):
    global bullets_lst, MISSED

    if not bullets_lst:
        return

    scale_b = dt * 60.0
    alives = []

    for bul in bullets_lst:

        fX, fY = direction_FROM_angle_deg(bul["angle"])
        bul["x"] =  bul["x"] + fX * bul["speed"] * scale_b
        bul["y"] =  bul["y"] + fY * bul["speed"] * scale_b

        if not inside_Playable_bounds(bul["x"], bul["y"]):

            MISSED  +=  1
            miss_change_FEEDBACK()  
            continue

        alives.append(bul)
    bullets_lst = alives

    if MISSED  >=  MAX_BULLET_MISSES:
        trigger_TO_gameOver()

def update_Enemies_fn(dt):
    global LIFE
    scale_en = dt * 60.0

    for en in enemies_lst:
        en["phase"] += 0.14 * scale_en

        dX = p_X - en["x"]
        dY = p_Y - en["y"]

        distance = math.sqrt(dX*dX + dY*dY)  +  1e-6
        vX = dX / distance
        vY = dY / distance

        en["x"] += vX * EN_SPEED * scale_en
        en["y"] += vY * EN_SPEED * scale_en

        MIN_Bounds = -LENGTH_GRID + MARGIN
        MAX_Bounds =  LENGTH_GRID - MARGIN

        en["x"] = clamp_method(en["x"],  MIN_Bounds,  MAX_Bounds)
        en["y"] = clamp_method(en["y"],  MIN_Bounds,  MAX_Bounds)


        if distance < PLAYER_HIT_R:
            LIFE = LIFE - 1
            life_change_FEEDBACK()  

            eX, eY = spawn_Pointing_randomly()
            en["x"], en["y"] = eX, eY
            if LIFE <= 0:
                trigger_TO_gameOver()

def handle_Collisions():
    global bullets_lst, SCORE

    if not bullets_lst:
        return
    new_Bullets = []
    
    for b in bullets_lst:
        HIT = False
        for en in enemies_lst:

            dx = en["x"] - b["x"]
            dy = en["y"] - b["y"]

            if math.sqrt(dx*dx + dy*dy) < ENEMY_HIT_R:
                SCORE = SCORE + 1
                eX, eY = spawn_Pointing_randomly()

                en["x"] = eX
                en["y"] = eY
                
                HIT = True
                break
            
        if not HIT:
            new_Bullets.append(b)

    bullets_lst[:] = new_Bullets


# ------------>>> Cheat: Rotate + Auto fire <<<-------------
def cheat_auto_fire(dt):
    global CHEAT_LIM_FIRE

    CHEAT_LIM_FIRE = CHEAT_LIM_FIRE - dt
    
    if CHEAT_LIM_FIRE > 0.0:
        return

    if len(bullets_lst) >= MAX_CHEAT_BULLETS:
        return

    fX, fY = direction_FROM_angle_deg(gun_ANGLE)

    best_idx_enemy = -1
    best_dis = 1e18

    for i, en in enumerate(enemies_lst):
        dx = en["x"] - p_X
        dy = en["y"] - p_Y

        target_dis = dx * fX + dy * fY
        if target_dis > CHEAT_RANGE_MAX or target_dis <= 0:
            continue

        pX = dx - target_dis * fX
        pY = dy - target_dis * fY
        perp_dis = math.sqrt(pX*pX + pY*pY)

        if perp_dis <= CHEAT_ERROR_WIDTH:

            if target_dis < best_dis:
                best_dis = target_dis
                best_idx_enemy = i

    if best_idx_enemy == -1:
        return

    en = enemies_lst[best_idx_enemy]
    dx = en["x"] - p_X
    dy = en["y"] - p_Y

    angle_TOWARDS_enemy = math.degrees(math.atan2(-dx, dy))

    fire_Bullet_fn(forced_angle=angle_TOWARDS_enemy, speed=CHEAT_SPEED_OF_BULLET)
    CHEAT_LIM_FIRE = CHEAT_INTERVAL_OF_FIRE

# --------------  >>>Inputss<<  -------------
def keyboard_Listener(keys, x, y):
    global LOCK_VIEW_ANGLE_FP, p_X, p_Y, gun_ANGLE
    global CHEAT_MODE, CHEAT_V

    if keys in [b'R', b'r']:
        game_RESET()

        return

    if game_OVER:
        return

    if keys in [b'C', b'c']:
        CHEAT_MODE = not CHEAT_MODE

        if not CHEAT_MODE:
            CHEAT_V = False
        print(f"Cheat Mode: {'ON' if CHEAT_MODE else 'OFF'}")
        return

    if keys in [b'V', b'v']:
        if CHEAT_MODE:
            CHEAT_V = not CHEAT_V
            print(f"Cheat (V): {'ON' if CHEAT_V else 'OFF'}")
            if (not CHEAT_V) and first_PERSON:
                LOCK_VIEW_ANGLE_FP = gun_ANGLE  
        return

    step = 18.0
    fX, fY = direction_FROM_angle_deg(gun_ANGLE)

    if keys in [b'W', b'w']:

        nX = p_X + fX * step
        nY = p_Y + fY * step
        if inside_Playable_bounds(nX, nY):
            p_X, p_Y = nX, nY

    if keys in [b'S', b's']:
        nX = p_X - fX * step
        nY = p_Y - fY * step
        if inside_Playable_bounds(nX, nY):
            p_X, p_Y = nX, nY

    if keys in [b'A', b'a']:

        if CHEAT_MODE:
            return
        gun_ANGLE = (gun_ANGLE + 6.0) % 360.0

    if keys in [b'D', b'd']:

        if CHEAT_MODE:
            return
        gun_ANGLE = (gun_ANGLE - 6.0) % 360.0

def special_KeyListener(keys, x, y):
    global c_Theta, c_Z

    if first_PERSON:
        return

    if keys == GLUT_KEY_LEFT:
        c_Theta = (c_Theta - 2.0) % 360.0

    if keys == GLUT_KEY_RIGHT:
        c_Theta = (c_Theta + 2.0) % 360.0

    if keys == GLUT_KEY_UP:
        c_Z = clamp_method(c_Z + 20.0, 120, 1100)

    if keys == GLUT_KEY_DOWN:
        c_Z = clamp_method(c_Z - 20.0, 120, 1100)

def mouse_Listener(button, state, x, y):
    global first_PERSON, LOCK_VIEW_ANGLE_FP
    if state != GLUT_DOWN:
        return

    if button == GLUT_LEFT_BUTTON:
        fire_Bullet_fn()

    if button == GLUT_RIGHT_BUTTON:
      first_PERSON = not first_PERSON
      if first_PERSON:
        if not CHEAT_V:
            LOCK_VIEW_ANGLE_FP = gun_ANGLE

        print(f"Camera: {'FIRST PERSON' if first_PERSON else 'THIRD PERSON'}")

def idle():
    global gun_ANGLE, last_TIME

    tm = glutGet(GLUT_ELAPSED_TIME) / 1000.0
    dtime = tm - last_TIME
    last_TIME = tm

    if dtime < 0.0:
        dtime = 0.0

    if dtime > 0.05:
        dtime = 0.05

    if not game_OVER:
        if CHEAT_MODE:
            gun_ANGLE = (gun_ANGLE + 240.0 * dtime) % 360.0
            cheat_auto_fire(dtime)

        update_bullets(dtime)
        handle_Collisions()
        update_Enemies_fn(dtime)

    glutPostRedisplay()

def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glViewport(0, 0, WIN_WIDTH, WIN_HEIGHT)

    camera_Setup()
    draw_Checkboard_floor()
    draw_Boundaries_fn()

    for enemy in enemies_lst:
        draw_Enemy(enemy)

    draw_Player()

    for bullet in bullets_lst:
        draw_Bullets(bullet)
    if not game_OVER:
        draw_Text(10, 770, f"Player Life Remaining: {LIFE}")
        draw_Text(10, 750, f"Game Score: {SCORE}")
        draw_Text(10, 730, f"Player Bullet Missed: {MISSED}")

    if game_OVER:

        msg_1 = f"Game is Over. Your Score is {SCORE}."
        msg_2 = f'Press "R" to RESTART the Game.'

        draw_Text(10, 770, msg_1)
        draw_Text(10, 750, msg_2)


    glutSwapBuffers()

def initGl():
    glClearColor(0, 0, 0, 1)
    glEnable(GL_DEPTH_TEST) 

def main():
    
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WIN_WIDTH, WIN_HEIGHT)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Bullet Frenzy")

    initGl()
    game_RESET()

    glutDisplayFunc(showScreen)

    glutKeyboardFunc(keyboard_Listener)
    glutSpecialFunc(special_KeyListener)
    glutMouseFunc(mouse_Listener)

    glutIdleFunc(idle)

    glutMainLoop()


if __name__ == "__main__":
    main()
