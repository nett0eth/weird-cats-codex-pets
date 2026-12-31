S='/home/user/src/'
CR=S+'crossing.mp4'; OH=S+'open-house-v5.mp4'; RT=S+'red-ticket-v4-horizontal-web.mp4'; LO=S+'lights-out-v4.mp4'
FR=S+'final-rush-launch-x.mp4'; SH=S+'weird-shelter-teaser-square-v3.mp4'; CC=S+'classic-cats-video.mp4'
KF=S+'kungfu-v1-1080.mp4'; CH=S+'chipmunks-v2-1080.mp4'; CO=S+'colosso-reveal.mp4'; RV=S+'reveal-teaser-v5.mp4'
WO=S+'weirdcats-who-owns-who-v6.mp4'; LG=S+'weird-legends-teaser-v4.mp4'; NP=S+'weirdcats_nft_-_the_night_prowl_v1_web.mp4'
OS=S+'the-ones-who-stayed-horizontal.mp4'
B0=11.1; BT=0.6275
# intro in seconds: (kind, src/text, start, dur, fade)
INTRO=[('card','IT BEGAN AS A SKETCH.',0,1.7),('clip',CR,1.4,2.0),('clip',CR,4.4,1.9),
       ('card','FOUR YEARS IN THE DARK.',0,1.6),('clip',CR,9.0,1.6),('clip',CR,10.2,B0-8.8)]
# beat section: (kind, src/text, start, beats)
BEATS=[('card','2026.',0,2),('clip',CR,12.0,2),('clip',CR,13.4,2),('clip',CR,18.3,2),('clip',CR,21.0,2),('clip',CR,24.0,2),
 ('card','THEY FOUND A HOME.',0,2),('clip',LO,0.5,2),
 ('clip',OH,10.5,1),('clip',OH,16.6,1),('clip',RT,4.5,1),('clip',LO,10.0,1),
 ('card','THEY FOUND YOU.',0,2),
 ('clip',FR,6.5,1),('clip',FR,10.7,1),('clip',SH,1.6,1),('clip',CC,7.6,1),('clip',KF,4.0,1),('clip',CH,5.0,1),
 ('card','41M+ VIEWS ON GIPHY.',0,2),('clip',CC,28.8,1),('clip',CC,13.5,1),
 ('card','THEN THEY LOOKED BACK.',0,2),('clip',CO,0.3,2),('clip',CO,4.0,2),('clip',CO,7.3,2),
 ('clip',CO,8.6,1),('clip',CO,10.5,1),('clip',RV,0.2,1),('clip',RV,21.0,1),('clip',WO,10.5,1),('clip',WO,13.0,1),('clip',LG,12.0,1),('clip',NP,9.5,1),
 ('card','THE FAMILY GREW.',0,2),('clip',CR,66.5,2),('clip',CR,69.0,1),('clip',CR,72.0,1),('clip',CR,74.5,2),
 ('clip',CR,79.5,2),('clip',CO,19.6,2),('clip',CR,76.0,4)]
OUTRO=[('card','THANK YOU FOR STAYING.',0,2.2),('end','',0,4.6)]
def timeline():
    T=[];t=0.0
    for k,s,a,d in INTRO: T.append((k,s,a,t,t+d,True)); t+=d
    kk=0
    for k,s,a,nb in BEATS: T.append((k,s,a,B0+kk*BT,B0+(kk+nb)*BT,False)); kk+=nb
    t=B0+kk*BT
    for k,s,a,d in OUTRO: T.append((k,s,a,t,t+d,False)); t+=d
    return T
if __name__=='__main__':
    T=timeline(); print(len(T), T[-1][4]); print(sum(x[2] for x in BEATS if False))
    kk=sum(b[3] for b in BEATS); print('beats',kk, B0+kk*BT)
