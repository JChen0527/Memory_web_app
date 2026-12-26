# 海邊、沙漠、草原的環境聲：Moodist 的錄音疊起來，頭尾交疊成循環
src=open(__file__.replace('mix2.py','mix.py')).read(); exec(src[:src.index("hp='highpass")])
hp='highpass=f=120'
out(bed('new/waves.mp3',-27,'highpass=f=70',12)+bed('new/seagulls.mp3',-43,'highpass=f=700,lowpass=f=6000',2)*.8,'reef.m4a',-25)
out(bed('new/wind.mp3',-29,'highpass=f=110,lowpass=f=2600',8)+bed('new/howling-wind.mp3',-40,'highpass=f=200,lowpass=f=1500',3)+bed('new/crickets.mp3',-50,'highpass=f=2500',40),'dune.m4a',-27)
out(bed('new/birds.mp3',-31,'highpass=f=700',14)+bed('new/wind-in-trees.mp3',-34,'highpass=f=150,lowpass=f=5000',4)+bed('new/beehive.mp3',-50,'highpass=f=150,lowpass=f=1800',4),'alp.m4a',-26)
