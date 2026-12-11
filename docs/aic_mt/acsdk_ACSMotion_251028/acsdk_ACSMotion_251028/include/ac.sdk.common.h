#pragma once

#include "ac.sdk.return.h"

#define SAFE_DELETE(p)			if(0!=(p)){ delete (p); (p) = 0;}
#define SAFE_DELETE_ARRAY(a)	if (a) { delete [] a; a=NULL; }

#define Lo(X) (uint8_t)(X&0x00ff) 
#define Hi(X) (uint8_t)((X>>8)&0x00ff)


#define KB (1024)
#define MB (KB*KB)

#ifdef _WIN32
	const char			ACDIR_SEP = '\\';

#include <Windows.h>
	typedef HINSTANCE	ACHandle;
#else
	const char			ACDIR_SEP = '/';
	typedef void*		ACHandle;
#endif

typedef signed char 		    s8;
typedef unsigned char 	        u8;
typedef signed short 		    s16;
typedef unsigned short 	        u16;
typedef signed long		        s32;
typedef unsigned long		    u32;
typedef signed long	long        s64;
typedef unsigned long long	    u64;	


