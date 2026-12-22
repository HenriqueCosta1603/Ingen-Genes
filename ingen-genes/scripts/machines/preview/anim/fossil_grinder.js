const r=Math.PI/180;
// t em segundos dentro de um ciclo de 4 s: fossil cai na moega, desce entre os rolos, vira po no pote
export function pose(t,B,T,P){const c=t/4;const w=Math.min(1,t/.35)*Math.min(1,(4-t)/.35);
 const g=(n)=>B[n].g;
 g('roller_l').rotation.z-=t*180*r;g('roller_r').rotation.z+=t*180*r;
 g('flywheel').rotation.z-=t*180*r;g('pulley').rotation.z-=t*180*2.5*r;
 const v=(t*180*r*6.4)%2.1;g('belt_l_lugs').position.y+=v;g('belt_r_lugs').position.y-=v;
 g('body').position.x+=Math.sin(t*47)*.12*w;g('body').position.y+=Math.abs(Math.sin(t*39))*.1*w;
 g('hopper').rotation.z+=Math.sin(t*41)*.6*r*w;
 g('needle').rotation.z+=(60-105*w+Math.sin(t*23)*6*w)*r;
 g('lever').rotation.x+=(-35+75*w)*r;
 g('cap').rotation.z+=Math.abs(Math.sin(t*14))*38*w*r;
 const k=Math.min(1,Math.max(0,(t-.3)/2.9));const f=g('fossil');f.position.y+=t<.3?(1-t/.3)*7:-k*11;f.rotation.z+=Math.sin(t*19)*7*r*w;f.rotation.x+=Math.sin(t*15)*5*r*w;f.scale.setScalar(1-.45*k);if(k>=1)f.visible=false;
 const q=Math.min(1,Math.max(.04,(t-.8)/2.8));g('powder').scale.y=q;
 const mk=(x,y,z,s,col,o=1)=>{const m=new T.Mesh(new T.BoxGeometry(s,s,s),new T.MeshLambertMaterial({color:col,transparent:o<1,opacity:o}));m.position.set(x,y,z);P.add(m)};
 if(t>.6&&t<3.7)for(let i=0;i<9;i++){const a=(t*2.2+i*.37)%1;mk(-6.5+((i*7)%5-2)*.8,8.6-a*4,3+((i*3)%4-1.5)*.8,.55,[0xece0c4,0xc6b391][i%2])}
 if(t>.4&&t<3.4)for(let i=0;i<7;i++){const a=(t*1.6+i*.29)%1;mk(-6.5+Math.sin(i*2.4)*(1+a*4),19-a*8,1+((i*5)%4)*.8,.7*(1-.4*a),[0x88837a,0xdccbaa,0x5e5a54][i%3])}
 if(w>.5)for(let i=0;i<5;i++){const a=(t*.8+i*.2)%1;mk(13.4+Math.sin(i*9+a*4)*1.2,29.5+a*9,-5.4,1.2+a*1.8,0x4b4a50,.55*(1-a))}
}
