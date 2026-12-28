// the light was worked out in Blender and lies in the corners of the faces, half as strong as it is
vec3 tone(vec3 c){ float m=max(c.r,max(c.g,c.b)); if(m<0.76)return c; float d=1.0-0.76; float n=1.0-d*d/(m+d-0.76); return mix(c*n/m,vec3(n),1.0-1.0/(0.15*(m-n)+1.0)); }
