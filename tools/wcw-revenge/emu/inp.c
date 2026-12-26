#include "m64p_plugin.h"
#include "m64p_types.h"
#include <stdlib.h>
#include <string.h>
#define E __attribute__((visibility("default")))
E volatile unsigned int g_btn[4];
E m64p_error PluginStartup(m64p_dynlib_handle h,void*c,void(*d)(void*,int,const char*)){return M64ERR_SUCCESS;}
E m64p_error PluginShutdown(void){return M64ERR_SUCCESS;}
E m64p_error PluginGetVersion(m64p_plugin_type*t,int*v,int*a,const char**n,int*c){if(t)*t=M64PLUGIN_INPUT;if(v)*v=0x10000;if(a)*a=0x020100;if(n)*n="s";if(c)*c=0;return M64ERR_SUCCESS;}
E void InitiateControllers(CONTROL_INFO i){for(int k=0;k<4;k++){i.Controls[k].Present=k<2;i.Controls[k].Plugin=PLUGIN_NONE;i.Controls[k].RawData=0;}}
E void GetKeys(int c,BUTTONS*b){b->Value=g_btn[c];}
E void ControllerCommand(int c,unsigned char*x){} E void ReadController(int c,unsigned char*x){}
E int RomOpen(void){return 1;} E void RomClosed(void){} E void SDL_KeyDown(int a,int b){} E void SDL_KeyUp(int a,int b){}
E void RenderCallback(void){}
