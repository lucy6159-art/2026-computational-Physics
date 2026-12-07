# ==========================================================================
#  q2_check_geometry_figs.py — Real-Sphere MC 검증 결과(검증 1~4)를 그림 4장으로 저장
#  전산물리학 2026 Final Project
# ==========================================================================
#   f18_1.png  검증 1: 현재 구에서 빛(남은 빛)의 행방 (빔 / 확산), 합 = 1
#   f18_2.png  검증 2: NEE 로 센 η vs 실제로 구멍에 들어간 몫 (±2σ)
#   f18_3.png  검증 3: ρ = 0 에서 보어 벽에 맞는 몫 (L 스캔) vs 1 − r²/(r²+L²)
#   f18_4.png  검증 4: ρ = 0 에서 Baffle 에 맞는 몫 (h 스캔) vs 면적 적분 F
#   실행 시간 약 1분. q2_check_geometry.py, mc_algorithm_consider_shape.py, mc_algorithm.py 와 같은 폴더에 둘 것.
#
# [AI 활용]
#   - Claude(Anthropic)에게 "검증 결과를 표가 아니라 그림으로, 검증 하나당 한 장씩 보여 주고 싶다"고 요청해서
#     이 코드를 받음. 검증 3·4 는 한 점 대신 L, h 를 바꿔 가며 정답 곡선과 비교하도록 넓힘.
#
# [내가 검토한 점]
#   - 검증 결과를 숫자 표로 받았을 때 한눈에 판단하기 어려워서, 검증 하나당 그림 한 장으로 바꾸게 함.
#   - 그림에서 MC 점이 정답 곡선(또는 정답 막대) 위에 놓이는지, |z| 가 2 안팎인지 보고 발표 13·15쪽에 씀.
# ==========================================================================
import numpy as np, json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
import mc_algorithm_consider_shape as ms
import q2_check_geometry as q
for name in ['Malgun Gothic', 'AppleGothic', 'NanumGothic', 'Noto Sans CJK KR']:     # 한글 폰트
    if name in {f.name for f in fm.fontManager.ttflist}:
        plt.rcParams['font.family'] = [name, 'DejaVu Sans']
        break
plt.rcParams.update({"axes.unicode_minus": False, "font.size": 9.5})
def clean(ax):
    for s in ['top','right']: ax.spines[s].set_visible(False)
labels=['직진 빔','확산 시료']
# 1
res=[ms.simulate(q.CURRENT,0.97,s,100_000,'fiber',seed=1)['loss'] for s in ['beam','diffuse']]
keys=[('escape','시료 쪽 탈출','#F28C28'),('abs_wall','구 벽 흡수','#9AA3AE'),('abs_baffle','Baffle 흡수','#D62728'),
      ('abs_bore','포트 벽 흡수','#8C564B'),('det_port','검출 포트','#0A8A3F'),('cut','추적 중단','#1F5FBF')]
fig,ax=plt.subplots(figsize=(3.3,3.1)); left=np.zeros(2)
for k,lab,c in keys:
    v=np.array([r[k]*100 for r in res]); ax.barh([0,1],v,left=left,color=c,label=lab,height=0.45)
    for i,(vi,li) in enumerate(zip(v,left)):
        if vi>6: ax.text(li+vi/2,i,f'{vi:.0f}',ha='center',va='center',color='white',fontsize=8.5,fontweight='bold')
    left+=v
for i,r in enumerate(res): ax.text(50,i+0.4,f'합 = {sum(r.values()):.6f}',ha='center',va='center',fontsize=9.5,color='#0B1437',fontweight='bold')
ax.set_yticks([0,1]); ax.set_yticklabels(labels); ax.set_ylim(1.62,-0.35); ax.set_xlim(0,100); ax.set_xticks([0,50,100])
ax.set_xlabel('빛의 행방 [%]')
ax.legend(fontsize=7.5,ncol=2,loc='upper center',bbox_to_anchor=(0.4,-0.24),frameon=False,columnspacing=0.8,handlelength=1.1)
clean(ax); fig.savefig('f18_1.png',dpi=300,bbox_inches='tight'); plt.close(fig)
# 2
o2=[]
for src in ['beam','diffuse']:
    sim=ms.ShapeMC(q.CURRENT,0.97,'hole',np.random.default_rng(5)); nee,real=[],[]
    for _ in range(20):
        r=sim.run(src,20_000); nee.append(r['eta']); real.append(r['loss']['det_port'])
    nee,real=np.array(nee),np.array(real); d=nee-real
    o2.append(dict(nee=nee.mean(),real=real.mean(),sn=nee.std(ddof=1)/np.sqrt(20),sr=real.std(ddof=1)/np.sqrt(20),pct=100*d.mean()/real.mean(),z=d.mean()/(d.std(ddof=1)/np.sqrt(20))))
fig,ax=plt.subplots(figsize=(3.3,3.1)); x=np.arange(2)
nv=np.array([o['nee'] for o in o2])*1e3; rv=np.array([o['real'] for o in o2])*1e3
ns=np.array([o['sn'] for o in o2])*2e3; rs=np.array([o['sr'] for o in o2])*2e3
ax.bar(x-0.19,nv,0.36,yerr=ns,capsize=3,color='#0A8A3F',label='NEE')
ax.bar(x+0.19,rv,0.36,yerr=rs,capsize=3,color='#1F5FBF',label='실제 도착')
for i,o in enumerate(o2):
    top=max(nv[i]+ns[i],rv[i]+rs[i]); ax.text(i,top+0.2,f'{o["pct"]:+.2f} %\nz = {o["z"]:+.2f}',ha='center',fontsize=8.5,color='#0B1437')
ax.set_xticks(x); ax.set_xticklabels(labels); ax.set_ylabel(r'검출 효율 η [$\times10^{-3}$]'); ax.set_ylim(0,6.6)
ax.legend(fontsize=8,loc='upper right',frameon=False); clean(ax)
fig.savefig('f18_2.png',dpi=300,bbox_inches='tight'); plt.close(fig)
# 3,4
def area_F(h,n_grid=500):
    bf=ms.Baffle(h); src,ns_=np.array([-ms.S_IN,0,0.]),np.array([1.,0,0])
    a=np.linspace(bf.r_in,np.sqrt(ms.R**2-ms.BAFFLE_OFFSET**2),n_grid+1); b=np.linspace(-ms.BAFFLE_WIDTH/2,ms.BAFFLE_WIDTH/2,n_grid+1)
    A,B=np.meshgrid((a[1:]+a[:-1])/2,(b[1:]+b[:-1])/2); P=A[...,None]*bf.u+B[...,None]*bf.v+ms.BAFFLE_OFFSET*bf.n
    inside=np.linalg.norm(P,axis=-1)<=ms.R; v=P-src; d2=np.sum(v**2,-1); u=v/np.sqrt(d2)[...,None]
    cs,cb=u@ns_,np.abs(u@bf.n); return np.sum(np.where(inside&(cs>0),cs*cb/(np.pi*d2),0))*(a[1]-a[0])*(b[1]-b[0])
NN=400_000; Ls=[2,5,10,15,20]; hs=[5,10,15,21.9,30]; bore=[]; baf=[]
with np.errstate(invalid='ignore',divide='ignore'):
    for i,L in enumerate(Ls): bore.append(ms.simulate(ms.Shape(L=L),0.0,'diffuse',NN,'fiber',seed=100+i)['loss']['abs_bore'])
    for i,h in enumerate(hs): baf.append(ms.simulate(ms.Shape(h_upper=h),0.0,'diffuse',NN,'fiber',seed=200+i)['loss']['abs_baffle'])
r_=ms.R_S; thb=[1-r_**2/(r_**2+L**2) for L in Ls]; thf=[area_F(h) for h in hs]
zb=[(m-t)/np.sqrt(t*(1-t)/NN) for m,t in zip(bore,thb)]; zf=[(m-t)/np.sqrt(t*(1-t)/NN) for m,t in zip(baf,thf)]
print('zb',np.round(zb,2),'zf',np.round(zf,2))
for fn,xs,mcv,curve_x,curve_y,xl,cur,curlab,ttl in [
    ('f18_3.png',Ls,bore,np.linspace(0,22,200),None,'시료 포트 깊이 L [mm]',10,'현재\nL = 10','1 − r²/(r²+L²)'),
    ('f18_4.png',hs,baf,np.linspace(2,32,24),None,'Baffle 높이 h [mm]',21.9,'현재\nh = 21.9','면적 적분 F')]:
    fig,ax=plt.subplots(figsize=(3.3,3.1))
    cy=1-r_**2/(r_**2+curve_x**2) if fn=='f18_3.png' else [area_F(h,300) for h in curve_x]
    ax.plot(curve_x,cy,'-',color='#D62728',lw=1.6,label=f'정답: {ttl}')
    ax.plot(xs,mcv,'o',color='#1F5FBF',ms=5.5,label='MC (ρ = 0)')
    cc='#B5651D' if fn=='f18_3.png' else '#D62728'                                  # 현재 치수: 모식도와 같은 색 (포트 벽 갈색, Baffle 빨강)
    ax.axvline(cur,color=cc,ls='--',lw=1.4); ax.text(cur+0.6,0.03 if fn=='f18_3.png' else 0.01,curlab,fontsize=8,color=cc,fontweight='bold')
    ax.set_xlabel(xl); ax.set_ylabel('포트 벽에 맞는 몫' if fn=='f18_3.png' else 'Baffle에 맞는 몫')
    ax.set_ylim(0,0.88 if fn=='f18_3.png' else 0.24); ax.grid(alpha=0.25); clean(ax)
    ax.legend(fontsize=8,loc='upper left',frameon=False)
    fig.savefig(fn,dpi=300,bbox_inches='tight'); plt.close(fig)
print(json.dumps(dict(o2=o2),default=float))
