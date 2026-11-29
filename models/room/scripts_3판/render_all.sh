#!/bin/sh
# render_all.sh : E 단계. roomB.blend 를 여러 시점으로 렌더한다 (결과: 임시 폴더 out\R_*.jpg). 그 뒤 make_sheets.py 로 묶는다.
# sh render_all.sh
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
CORN="sw:-1.95,-2.7,1.6:1,1.5,1.1:15 se:1.95,-2.7,1.6:-1,1.5,1.1:15 nw:-1.3,2.7,1.6:1,-1.5,1.0:15 ne:1.95,2.7,1.6:-1,-1.5,1.0:15"
E="F05_enlarger+F05_enlarger__filter_drawer+F05_enlarger__neg_carrier+F05_enlarger__focus_knob+P15_easel"
B="P08_chem_bottle_0+P08_chem_bottle_1+P08_chem_bottle_2+P08_chem_bottle_3+P08_chem_bottle_4"
SK="F03_sink_counter+F03_wing_board_s+F03_wing_board_n"
# 1) 방 전체: 네 구석 눈높이(중립 / 붉은 안전등) + 위에서
sh run.sh look.py roomB.blend R res=900 $CORN
sh run.sh look.py roomB.blend Rred res=900 red $CORN
sh run.sh look.py roomB.blend R res=900 noceil top:0,0,8:0,0.001,0
sh run.sh look.py roomB.blend Rh res=900 hidden noceil top:0,0,8:0,0.001,0
# 2) 처음 상태: 따로 + 제자리
sh run.sh look.py roomB.blend R res=640 \
 solo=cam_a:P18_film_camera:215,20 solo=cam_b:P18_film_camera:20,25 solo=cloth:N07_camera_cloth:215,30 \
 solo=tank_a:P12_dev_tank+P04_key:30,25 solo=easel_a:P15_easel:30,35 solo=grad_a:P11_graduate:20,10 \
 solo=bott_a:$B:10,15 solo=stor:N15_storage_bottle_0+N15_storage_bottle_1+N15_storage_bottle_2:10,15 \
 solo=tray_a:P07_dev_tray_0+P10_tongs_0:40,35 solo=tray_b:P07_dev_tray_0+P10_tongs_0:-50,15 \
 solo=fan_a:R11_vent:35,10 solo=sw_a:N03_fan_switch:30,10 solo=brk_a:N04_breaker_box:-70,10 solo=bolt_a:N05_door_bolt+N05_door_bolt_keeper:-110,15 \
 solo=lb_a:P14_light_box+P14_light_box__glass:20,50 solo=sink_a:$SK:35,25 solo=sink_b:$SK:-70,10 \
 solo=cab_a:F10_flat_file:25,20 solo=cab_b:F10_flat_file:-40,15 solo=desk_a:F02_desk+F02_desk__drawer+F02_desk__drawer_cavity:215,20 \
 solo=filt_a:P23_safelight_filters:200,50 solo=enl_a:$E:25,15 solo=enl_b:$E:-50,10 solo=cord_a:R08_bulb+R08_bulb_socket+R08_bulb_cord+R08_bulb__pull_cord:30,5 \
 desk:0.5,1.9,1.6:2.0,1.2,0.9:22 tank_p:-1.3,1.1,1.5:-2.13,0.88,0.95:50 bench:-0.6,1.7,1.6:-2.0,2.25,1.2:22 sinkS:-0.9,-0.2,1.55:-2.25,-0.95,1.2:24 \
 trays:-1.2,0.0,1.6:-1.9,0.0,0.75:22 enl_p:-1.0,2.0,1.6:-1.9,2.4,1.42:50 fanwall:-0.7,-1.0,1.6:-2.25,-1.4,1.75:22 sw_p:-1.5,-0.9,1.45:-2.25,-1.12,1.4:50 \
 door:0.75,1.2,1.6:0.95,3.0,1.4:20 bolt_p:0.8,2.2,1.4:1.0,2.98,1.277:60 brk_p:1.1,2.1,1.55:1.36,3.0,1.5:50 lb_p:-1.2,1.75,1.5:-1.8,1.75,1.0:40 \
 sink:-0.55,0.0,1.6:-2.25,0.0,1.25:18 cab_p:-0.6,-1.0,1.6:-1.9,-1.6,0.6:24 safel:-1.2,0.5,1.7:-2.1,0.0,1.95:60 cord_p:0.9,-1.0,1.6:0.0,0.0,1.9:35 \
 wall_p:-0.4,0.3,1.55:-2.25,0.2,1.5:24 warn_p:-1.2,-1.3,1.6:-2.25,-1.35,1.6:40
# 3) 시작할 때 꺼 두는 것(__hidden)을 켠 모습
sh run.sh look.py roomB.blend Rh res=640 hidden \
 solo=frame_a:N16_photo_frame__hidden:-150,10 solo=lb_h:P14_light_box+P14_light_box__glass+N10_film_strip_lightbox__hidden:20,50 \
 line:0.3,-0.9,1.6:-0.8,0.6,1.75:24 floor:0.1,0.6,1.6:-0.8,1.25,0.0:28 trays:-1.2,0.0,1.6:-1.9,0.0,0.75:22 frame_p:1.2,1.9,1.6:2.25,2.45,1.5:40 \
 safel:-1.2,0.5,1.7:-2.1,0.0,1.95:60 deskH:1.0,1.4,1.6:1.9,1.45,0.8:35
# 4) 움직이는 부품을 연 자세 (확인용 사본 tmp_test.blend)
TAILN=2 sh run.sh t.py roomB.blend fix_generated.open_pose
sh run.sh look.py tmp_test.blend Ro res=640 hidden \
 solo=cam_open:P18_film_camera:60,35 solo=cam_top:P18_film_camera:215,55 solo=drawer:F02_desk+F02_desk__drawer+F02_desk__drawer_cavity:215,40 \
 solo=tank_open:P12_dev_tank+P04_key:30,50 solo=brk_open:N04_breaker_box:-110,10 solo=easel_open:P15_easel:30,30 solo=fan_open:R11_vent:40,15 \
 solo=grad_liq:P11_graduate:20,10 solo=sw_on:N03_fan_switch:30,10 solo=bolt_lock:N05_door_bolt+N05_door_bolt_keeper:-110,15 \
 drawer_p:0.9,0.5,1.5:1.5,0.97,0.55:35 carrier_p:-1.25,1.75,1.62:-1.93,2.2,1.42:55 knob_p:-1.5,2.9,1.55:-1.95,2.536,1.396:60 fdrawer_p:-1.2,2.75,1.62:-1.66,2.55,1.5:60
