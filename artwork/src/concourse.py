"""Vector artwork for the analytic walk in Fig. 1. All lengths in SVG user units."""
import math
from ink import I,B,O,T,W,M,tint
def gradient(a,name,palette,angle=0):
 x=math.cos(math.radians(angle));y=math.sin(math.radians(angle))
 a.a(f'<defs><linearGradient id="{name}" x1="{.5-.5*x:.3f}" y1="{.5-.5*y:.3f}" x2="{.5+.5*x:.3f}" y2="{.5+.5*y:.3f}">'+''.join(f'<stop offset="{k/(len(palette)-1):.4f}" stop-color="{v}"/>' for k,v in enumerate(palette))+'</linearGradient></defs>')
 return f'url(#{name})'
def oval(a,x,y,w,h,fill,edge='none',sw=0,ang=0):
 a.a(f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{h}" fill="{fill}" stroke="{edge}" stroke-width="{sw}" transform="rotate({ang} {x} {y})"/>')
def walk(a,x,y,h,c,k):
 # Anatomical side view. The point on the ground is the ground projection of the hip.
 dark='#102B45';cloth='#1C3D58';shade='#192F48';skin='#CC7952';light='#F7B881'
 main=gradient(a,'jacket'+str(k),[tint(c,.35,I),c,tint(c,.13),tint(c,.25)],-24)
 far=gradient(a,'arm'+str(k),[tint(c,.40,I),c],-50)
 trousers=gradient(a,'trousers'+str(k),['#15334F','#294866','#1C3853','#0C2843'],-6)
 pack=gradient(a,'pack'+str(k),['#2B4B60','#59788A','#244765'],-19)
 def p(path,f,s='none',z=.95):
  a.path(path,s,z,'',f)
 def l(path,s,z):p(path,'none',s,z)
 def sub(t):a.a('<g transform="'+t+'">')
 def end():a.a('</g>')
 sub(f'translate({x:.3f} {y:.3f}) scale({h/200:.4f})')
 # Turns are about the ground-normal axis, so time is encoded by samples and not anatomy.
 a.a('<g opacity=".14">')
 oval(a,-20,-.2,71,6.4,'#34556C',ang=-4.5)
 p('M-40 -3 L-98 -23 L-88 -27 L-55 -17 L-27 -17 L10 -6 L50 -8 L47 -4 L14 1Z','#244B65')
 end()
 a.a('<g transform="skewY(-4.4)">')
 def shoe(u,v,r,front):
  sub(f'translate({u} {v}) rotate({r})')
  p('M-6 -11 L5 -11 L5 -4 L7 -1 L-5 0Z','#D6DFE3',dark)
  p('M-7 -5 Q-4 -1 4 -5 L10 -2 L15 1 L22 3 Q25 4 25 8 L-7 8 Q-10 3 -7 -5Z',dark if not front else '#203D55',dark)
  p('M-8 3 L-2 3 L3 5 L12 5 Q19 4 22 3 L25 6 Q20 10 12 9 L-7 9Z','#FFF9E9',dark,.8)
  l('M-5 6.7 L1 6.7 M5 7.7 L10 7.7 M15 6.7 L20 5.9','#90A7AF',.75)
  p('M-5 -2 L0 -1 L4 3 L-2 2Z',tint(c,.28))
  l('M5 -3 L2 -1 M9 -1 L6 1 M12 0 L10 2',W,.9)
  end()
 # Lead and trailing legs. The faster pose extends the stride.
 if k==0:
  p('M-12 -93 L8 -94 L17 -67 L25 -51 L25 -47 L30 -12 L15 -10 L8 -42 L-9 -66Z',dark,dark)
  shoe(22,-9,-3,False)
  p('M-18 -95 L6 -98 L-3 -65 L-11 -45 L-10 -40 L-27 -12 L-43 -20 L-31 -45Z',trousers,dark,1.3)
  shoe(-36,-15,27,True)
  p('M-43 -19 L-27 -13 L-25 -18 L-40 -25Z','#496778')
  l('M-11 -86 L-21 -47 L-34 -25 M-28 -46 L-21 -44 M-20 -42 L-15 -43','#58778A',1.4)
 elif k==1:
  p('M-12 -93 L3 -94 L-11 -46 L-14 -41 L-39 -10 L-52 -18 L-31 -48 L-24 -77Z',dark,dark)
  shoe(-45,-14.2,29,False)
  p('M-22 -98 L6 -97 L12 -78 L24 -55 L24 -50 L42 -14 L26 -7 L6 -45 L-15 -67 L-21 -81Z',trousers,dark,1.3)
  shoe(35,-10,-9,True)
  p('M24 -12 L40 -19 L43 -13 L27 -7Z','#466074')
  l('M-13 -92 L-9 -72 L13 -49 L32 -16 M14 -48 L21 -51 M18 -46 L22 -46','#59778A',1.45)
 else:
  p('M-10 -97 L6 -96 L24 -74 L35 -52 L49 -14 L34 -8 L16 -43 L-17 -71Z',dark,dark)
  shoe(41,-9.8,-10,False)
  p('M-22 -97 L9 -95 L-6 -67 L-16 -43 L-20 -39 L-44 -13 L-57 -25 L-34 -51Z',trousers,dark,1.3)
  shoe(-50,-18.2,35,True)
  p('M-57 -24 L-52 -29 L-40 -17 L-44 -12Z','#50697B')
  l('M-11 -83 L-25 -47 L-49 -24 M-32 -50 L-25 -46 M-26 -47 L-20 -47','#617F91',1.35)
 # Arms have independent elbow and wrist angles.
 def arm(near,forward):
  sub('translate(-5 -148)')
  if forward:
   sub('rotate(-37)' if k==2 else 'rotate(-26)')
  else:sub('rotate(31)' if k else 'rotate(25)')
  fill=main if near else far
  p('M-10 -1 C-10 -15 9 -14 10 -3 L10 13 L9 27 L11 34 L10 37 Q5 42 -9 39 L-10 31 L-9 19Z',fill,dark,1.35)
  p('M-9 3 L-5 16 L-6 26 L1 34 L-9 31Z',tint(c,.28,I))
  l('M4 -3 Q7 -1 7 9 M-5 26 L1 29 M-5 31 L5 35',tint(c,.42),1.4)
  sub('translate(0 34) rotate('+str((-26 if k==2 else -15) if forward else -12)+')')
  p('M-8 0 Q3 -4 9 0 L8 11 L7 20 L7 30 L-6 30 L-8 17 L-10 7Z',fill,dark,1.3)
  p('M-9 4 L2 8 L-6 9 L0 22 L-6 26Z',tint(c,.30,I))
  p('M-6 29 L7 29 L6 33 L-6 33Z',dark,dark,.55)
  p('M-5 33 L4 33 L7 36 L7 43 L4 46 L-1 46 L-5 42Z',skin,dark,1)
  l('M4 35 L4 41 L2 43',light,1.35)
  if near:p('M-7 26 L7 26 L7 29 L-7 29Z','#D7EAED',dark,.4)
  end();end();end()
 arm(False,k==1)
 # Neck, ear, hair and backpack.
 p('M-8 -164 L-6 -181 L11 -174 L10 -161 L3 -149 L-8 -155Z',skin,dark,1)
 p('M-8 -169 L-7 -184 Q-7 -200 8 -198 Q20 -199 20 -187 L20 -183 L24 -178 L21 -177 L20 -174 L20 -171 Q20 -165 15 -165 L9 -166 L5 -168Z',skin,dark,1.25)
 p('M16 -191 L19 -188 L19 -182 L23 -178 L19 -178 L18 -171 L14 -170 L12 -172Z',light)
 p('M-9 -175 Q-12 -181 -14 -185 L-12 -186 L-14 -190 L-12 -192 Q-10 -200 -2 -199 Q1 -204 11 -201 L22 -199 L20 -197 L24 -195 Q23 -190 16 -190 L11 -190 L9 -185 L7 -183 L5 -184 L4 -180 L0 -174 L-5 -172Z','#122D45',dark,1)
 p('M-10 -192 Q-5 -200 7 -199 L17 -197 L9 -196 L11 -195 L1 -196Z','#3A5866')
 l('M-9 -188 L-4 -190 M-8 -184 L-5 -185','#526975',.95)
 oval(a,4,-181.2,3,4,skin)
 l('M2 -182 Q5 -184 5 -179','#934939',1.1)
 l('M15 -184 L19 -184 M17 -182 L17.5 -182 M17 -174 L20 -174',dark,1.25)
 p('M11 -169 Q20 -166 21 -172 L20 -167 Q17 -162 11 -166Z',dark)
 p('M-15 -159 L-6 -166 L8 -161 L14 -155 L17 -142 L13 -128 L14 -112 L11 -106 L13 -96 Q1 -91 -24 -95 L-25 -111 L-22 -133Z',main,dark,1.6)
 p('M-20 -131 L-9 -112 L6 -108 L-5 -107 L3 -98 L-22 -97Z',tint(c,.25,I))
 p('M-14 -161 L-21 -161 L-26 -171 L-20 -177 Q-12 -174 -4 -172 L8 -164 L8 -158 L-5 -163 L-8 -156Z',main,dark,1.2)
 l('M-22 -170 L-14 -171 L-3 -167 L2 -164',tint(c,.55),1.8)
 l('M10 -157 Q16 -148 12 -135 L11 -112 L9 -99',tint(c,.39,I),1.4)
 p('M-25 -100 Q-10 -96 12 -101 L13 -94 Q-10 -89 -25 -94Z',dark)
 l('M-5 -111 L9 -115',tint(c,.52),1.8)
 p('M-31 -161 Q-40 -161 -43 -145 L-44 -121 Q-44 -113 -39 -109 L-19 -106 L-15 -122 L-14 -151 L-20 -160Z',pack,dark,1.7)
 p('M-41 -140 L-33 -138 L-35 -112 L-42 -115Z','#223A4B',dark,.8)
 p('M-43 -150 L-33 -149 L-34 -145 L-44 -146Z','#D4E1DF')
 p('M-34 -125 L-19 -122 L-22 -109 L-37 -111Z','#113247',dark,1)
 l('M-33 -157 L-28 -158 L-20 -156 M-41 -137 L-36 -136 L-37 -130 M-29 -144 L-29 -136','#ABC8CE',1.3)
 l('M-23 -154 Q-5 -171 4 -151 L8 -132 Q4 -122 -17 -125',dark,6)
 l('M-21 -156 Q-9 -165 1 -154 L5 -145','#66818B',1.8)
 arm(True,k!=1)
 end();end()

