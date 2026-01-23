#Task1------------->>>> Building a House in Rainfall <<<<----------------

from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random, time
import math

w_width, w_height = 1000, 700     
LEFT, RIGHT, BOTTOM, TOP = -250, 250, -250, 250   

DAY_CLR   = (1.0, 1.0, 1.0)       
EVE_CLR   = (0.5, 0.5, 0.5)        
NIGHT_CLR = (0.0, 0.0, 0.0)        

YARD_CLR     = (0.58, 0.40, 0.10) 
TREE_BASE_CLR = (0.00, 0.75, 0.00) 
TREE_TOP  = (0.45, 0.55, 0.10) 
HOUSE_WALLS     = (0.99, 0.94, 0.90) 
HOUSE_ROOF      = (0.45, 0.00, 0.75) 
DOOR_CLR      = (.35, 0.35, 0.50) 
WIN_CLR    = (0.0, 0.1, 0.4) 
WIN_GRILL      = (0.75, 0.75, 0.75) 

# ---------->>> Scene layout value <<<----------

HORIZON_HEIGHT      = 70              
TREE_INSIDE_YARD  = HORIZON_HEIGHT - 80  
TREE_HEIGHT       = 70               
TOP_OF_HOUSE    = 25  
BASE_OF_HOUSE   = -80               
ROOFTOP     = 90              
ROOFOVER    = 15              

CURRENT_BG = [0.0, 0.0, 0.0]       
TRANSITION_ACTIVE = False       
TRANSITION_STAGES = []          
DURATION = 1.7                  
CURRENT_STATE = "NIGHT"          

def l_interpolation(btm,lft,t): 
    temp = btm + (lft - btm) * t
    return temp # Linear interpolation

def mix_clr(clr0,clr1,t):                        
    return (l_interpolation(clr0[0],clr1[0],t),
            l_interpolation(clr0[1],clr1[1],t),
            l_interpolation(clr0[2],clr1[2],t))

def transition_BEGIN(mode):

    global TRANSITION_ACTIVE, TRANSITION_STAGES, CURRENT_STATE
    if mode == CURRENT_STATE:
        return 

    NOW = time.time()
    TRANSITION_STAGES = []
    if mode == "DAY":
        TRANSITION_STAGES.append((tuple(CURRENT_BG), EVE_CLR, NOW))
        TRANSITION_STAGES.append((EVE_CLR, DAY_CLR, NOW + DURATION))

    else:
        TRANSITION_STAGES.append((tuple(CURRENT_BG), EVE_CLR, NOW))
        TRANSITION_STAGES.append((EVE_CLR, NIGHT_CLR, NOW + DURATION))

    TRANSITION_ACTIVE = True
    CURRENT_STATE = mode

def updating_BG_clr():

    global TRANSITION_ACTIVE, CURRENT_BG

    if not TRANSITION_ACTIVE: 
        return

    NOW = time.time()
    ACTIVE = None
    for clr0, clr1, t0 in TRANSITION_STAGES:
        t1 = t0 + DURATION
        if NOW <= t1:
            ACTIVE = (clr0, clr1, t0, t1)
            break
    if ACTIVE == None:
        CURRENT_BG[:] = list(TRANSITION_STAGES[-1][1])
        TRANSITION_ACTIVE = False
        return
    
    clr0, clr1, t0, t1 = ACTIVE
    f = max(0.0, min(1.0, (NOW - t0) / (t1 - t0)))
    tp = mix_clr(clr0, clr1, f)
    CURRENT_BG[:] = list(tp)

# ---------- Rain setup ----------
RAINDROPS = 120                   
RAIN_PAD_X  = 160                   
RAIN_PAD_TOP = 100                  
raindrp_lst = []                     
bending_angle = 0.0                   

def rain_init():
    raindrp_lst.clear()

    for j in range(RAINDROPS):

        lr = LEFT - RAIN_PAD_X
        rr = RIGHT + RAIN_PAD_X
        Rx = random.uniform(lr, rr)
        Ry = random.uniform(BOTTOM, TOP + RAIN_PAD_TOP)
        length = random.uniform(14, 28)
        speed = random.uniform(3.5, 6.5)
        raindrp_lst.append([Rx, Ry, length, speed])

def update_rain():

    dir_x = math.sin(bending_angle) * 0.8
    dir_y = math.cos(bending_angle)

    lb, rb = LEFT - RAIN_PAD_X, RIGHT + RAIN_PAD_X
    for rt in raindrp_lst:

        rt[0] = rt[0] + dir_x * rt[3]        
        rt[1] = rt[1] - dir_y * rt[3]        

        if rt[0] < lb: 
            rt[0] += (rb - lb)
        elif rt[0] > rb:
            rt[0] -= (rb - lb)
        if rt[1] < BOTTOM - 10: 
            rt[1] = TOP + random.uniform(10, RAIN_PAD_TOP)

def rain_Draw():

    dir_x = math.sin(bending_angle)
    dir_y = math.cos(bending_angle)
    glLineWidth(2)

    glBegin(GL_LINES)
    for Rx, Ry, length, rr in raindrp_lst:
        glColor3f(0.4, 0.7, 1.0) 
        glVertex2f(Rx, Ry)
        glVertex2f(Rx + dir_x * length, Ry - dir_y * length)
    glEnd()

# ---------- >>> Scene Drawing Functions <<<----------
def sky_Draw():

    glColor3f(*CURRENT_BG)
    glBegin(GL_QUADS)

    glVertex2f(LEFT, HORIZON_HEIGHT)
    glVertex2f(RIGHT, HORIZON_HEIGHT)
    glVertex2f(RIGHT, TOP)
    glVertex2f(LEFT, TOP)
    glEnd()

def yard_Draw():
    glColor3f(*YARD_CLR)
    glBegin(GL_TRIANGLES)

    glVertex2f(LEFT, BOTTOM); glVertex2f(RIGHT, BOTTOM); glVertex2f(RIGHT, HORIZON_HEIGHT)
    glVertex2f(LEFT, BOTTOM); glVertex2f(RIGHT, HORIZON_HEIGHT); glVertex2f(LEFT, HORIZON_HEIGHT)
    glEnd()

def tree_Draw(centerX, baseY, W = 36):

    l_corner, r_corner = centerX - W/2, centerX + W/2
    t_tip = baseY + TREE_HEIGHT

    glBegin(GL_TRIANGLES)
    glColor3f(*TREE_BASE_CLR); glVertex2f(l_corner, baseY)
    glColor3f(*TREE_BASE_CLR); glVertex2f(r_corner, baseY)
    glColor3f(*TREE_TOP);  glVertex2f((l_corner + r_corner)/2, t_tip)
    glEnd()

def draw_the_row_of_tree():
    start_tree, space, num = -230, 35, 15
    for _ in range(num):
        tree_Draw(start_tree + _ * space, TREE_INSIDE_YARD)

def house_draw():

    l_corner, r_corner = -135, 135
    glColor3f(*HOUSE_WALLS)
    glBegin(GL_TRIANGLES)
    glVertex2f(l_corner, BASE_OF_HOUSE); glVertex2f(r_corner, BASE_OF_HOUSE); glVertex2f(r_corner, TOP_OF_HOUSE)
    glVertex2f(l_corner, BASE_OF_HOUSE); glVertex2f(r_corner, TOP_OF_HOUSE);  glVertex2f(l_corner, TOP_OF_HOUSE)
    glEnd()

    glColor3f(*HOUSE_ROOF)
    glBegin(GL_TRIANGLES)
    glVertex2f(l_corner, TOP_OF_HOUSE); glVertex2f(r_corner, TOP_OF_HOUSE); glVertex2f(0, ROOFTOP)
    glEnd()

    glBegin(GL_TRIANGLES)
    glColor3f(*HOUSE_ROOF)
    glVertex2f(l_corner - ROOFOVER, TOP_OF_HOUSE); glVertex2f(l_corner, TOP_OF_HOUSE); glVertex2f(0, ROOFTOP)
    glVertex2f(r_corner, TOP_OF_HOUSE); glVertex2f(r_corner + ROOFOVER, TOP_OF_HOUSE); glVertex2f(0, ROOFTOP)
    glEnd()

    door_w, door_h =  45, 80
    doorX0, doorX1 =  -door_w/2, door_w/2
    doorY0, doorY1 =  BASE_OF_HOUSE, BASE_OF_HOUSE + door_h

    glColor3f(*DOOR_CLR)
    glBegin(GL_TRIANGLES)
    glVertex2f(doorX0, doorY0); glVertex2f(doorX1, doorY0); glVertex2f(doorX1, doorY1)
    glVertex2f(doorX0, doorY0); glVertex2f(doorX1, doorY1); glVertex2f(doorX0, doorY1)
    glEnd()

    def WINDOW(centerX, centerY, side=42):

        btm, lft = centerX - side/2, centerY - side/2
        tp, rt = centerX + side/2, centerY + side/2

        # --->>window glass<<---
        glColor3f(*WIN_CLR)
        glBegin(GL_TRIANGLES)
        glVertex2f(btm, lft); glVertex2f(tp, lft); glVertex2f(tp, rt)
        glVertex2f(btm, lft); glVertex2f(tp, rt); glVertex2f(btm, rt)
        glEnd()

        # ---->>Window pane<<---
        glColor3f(*WIN_GRILL)
        glLineWidth(2)
        glBegin(GL_LINES)
        glVertex2f(centerX, lft); glVertex2f(centerX, rt)
        glVertex2f(btm, centerY); glVertex2f(tp, centerY)
        glEnd()

    WINDOW(-70, 5)
    WINDOW(70, 5)

# ---------->>> Setup OpenGL <<<<----------
def setup_projection():

    glViewport(0, 0, w_width, w_height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(LEFT, RIGHT, BOTTOM, TOP, 0, 1)
    glMatrixMode(GL_MODELVIEW)

# ---------- >>>Display & update functions <<----------
def display_fn():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    setup_projection()
    updating_BG_clr()

    #--->Draw<----
    sky_Draw()
    yard_Draw()
    draw_the_row_of_tree()
    house_draw()
    rain_Draw()
    glutSwapBuffers()          

def animate_fn():
    update_rain()
    glutPostRedisplay()

# ---------->>>>> Keyboard controls system <<<----------
def keyboard(button, Rx, Ry):

    if button == b'1': 
        transition_BEGIN("DAY")  

    if button == b'2': 
        transition_BEGIN("NIGHT") 

def special_keys(button, Rx, Ry):

    global bending_angle

    if button == GLUT_KEY_LEFT:  
        bending_angle -= 0.05   
    if button == GLUT_KEY_RIGHT: 
        bending_angle += 0.05  

    bending_angle = max(-math.pi/7, min(math.pi/7, bending_angle)) 

# ---------- Main entry point ----------
def main():

    global CURRENT_STATE
    CURRENT_BG[:] = list(NIGHT_CLR)   
    CURRENT_STATE = "NIGHT"

    rain_init()
    glutInit()

    glutInitDisplayMode(GLUT_RGBA | GLUT_DOUBLE | GLUT_DEPTH)
    glutInitWindowSize(w_width, w_height)
    glutCreateWindow(b"Lab1-->Task 1: House in rainfall")
    glutDisplayFunc(display_fn)
    glutIdleFunc(animate_fn)
    glutKeyboardFunc(keyboard)
    glutSpecialFunc(special_keys)
    glutMainLoop()


if __name__ == "__main__":
    main()

#Task2 ----------->>>> Building the Amazing Box <<<<------------------
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time, math

w_width, w_height = 900, 700
left, right, bottom, top = -1.0, 1.0, -1.0, 1.0

# Boundary box(Logical)
Left_B, Right_B = -0.9, 0.9

Bottom_B, Top_B = -0.9, 0.9
#------------>States<------------
points_lst = []  
base_speed = 0.35 
last_frm_time = time.time()       
blinkON_flag = False           
frozen_tgle = False             
    

# ------>Needed Functions<-------
def covrt_screen_to_OG_world(mX, mY):
    x = left + (mX / float(w_width)) * (right - left)
    y = top - (mY / float(w_height)) * (top - bottom)  
    return x, y

def random_diagonal_Direc():
    sign_x = random.choice([-1.0, 1.0])
    sign_y = random.choice([-1.0, 1.0])
    const_speed = 1.0 / math.sqrt(2.0)
    return sign_x * const_speed, sign_y * const_speed


def clamp_method(val, low_lim, high_lim): 
    return max(low_lim, min(high_lim, val))

def spawning_point_At(x, y):
    x = clamp_method(x, Left_B, Right_B)
    y = clamp_method(y, Bottom_B, Top_B)

    vX, vY = random_diagonal_Direc()
    r, g, b = [random.uniform(0.2, 1.0) for v in range(3)]
    points_lst.append([x, y, vX, vY, r, g, b])

# --------------> Update <----------------

def update_fn(delta_tm):
    if frozen_tgle :
        return

    for pt in points_lst:
        x, y, vX, vY, r, g, b = pt

        next_X = x + vX  *  base_speed * delta_tm
        next_Y = y + vY  *  base_speed * delta_tm

        if next_X < Left_B:
            bx = (Left_B - next_X)
            next_X = Left_B + bx
            vX = abs(vX)


        elif next_X > Right_B:
            xb = (next_X - Right_B)
            next_X = Right_B - xb
            vX = -abs(vX)


        if next_Y < Bottom_B:
            by = (Bottom_B - next_Y)
            next_Y = Bottom_B + by
            vY = abs(vY)


        elif next_Y > Top_B:
            yb = (next_Y - Top_B)
            next_Y = Top_B - yb
            vY = -abs(vY)

        
        pt[0], pt[1], pt[2], pt[3] = next_X, next_Y, vX, vY
        
def points_Draw():

    glPointSize(8)

    blinking_Phase = (time.time() % 1.0) if blinkON_flag  else  0.0
    shown_Color = (blinking_Phase < 0.5)

    glBegin(GL_POINTS)

    for x, y, vX, vY, r, g, b in points_lst:
        if not shown_Color and blinkON_flag:
            glColor3f(0, 0, 0)  
        else:
            glColor3f(r, g, b)
        glVertex2f(x, y)
    glEnd()

# -------------> GLUT CallBacks <--------------

def display():
    glClearColor(0, 0, 0, 1)  # For Black background
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(left, right, bottom, top, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    points_Draw()
    glutSwapBuffers()

def idle_fn():

    global last_frm_time
    now_tm = time.time()
    delta_tm = now_tm - last_frm_time
    last_frm_time = now_tm
    update_fn(delta_tm)
    glutPostRedisplay()

def mouse_fn(button_key, states, mX, mY):

    global blinkON_flag
    if states != GLUT_DOWN:
        return
    
    if frozen_tgle:
        return
    
    if button_key == GLUT_RIGHT_BUTTON:
        xW, yW = covrt_screen_to_OG_world(mX, mY)
        spawning_point_At(xW, yW)

    elif button_key == GLUT_LEFT_BUTTON:
        blinkON_flag = not blinkON_flag

def special_key(K, x, y):
    global base_speed

    if frozen_tgle:
        return
    
    if K == GLUT_KEY_UP:
        base_speed = min(base_speed * 1.3, 4.0)

    elif K == GLUT_KEY_DOWN:
        base_speed = max(base_speed / 1.3, 0.1)

def keyboard_fn(key, x, y):
    global frozen_tgle

    if key == b' ':
        frozen_tgle = not frozen_tgle

    elif key == b'\x1b':  #esc
        glutLeaveMainLoop()

def main():

    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGBA | GLUT_DEPTH)
    glutInitWindowSize(w_width, w_height)
    glutCreateWindow(b"Lab1-->Task 2: Amazing Box")
    glutDisplayFunc(display)
    glutIdleFunc(idle_fn)
    glutMouseFunc(mouse_fn)
    glutSpecialFunc(special_key)
    glutKeyboardFunc(keyboard_fn)
    glutMainLoop()

if __name__ == "__main__":
    main()
