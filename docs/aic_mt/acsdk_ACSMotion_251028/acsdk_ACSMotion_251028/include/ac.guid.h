#pragma once

#ifndef __ACGUID_DEFINED__
#define __ACGUID_DEFINED__
#if defined(__midl)
typedef struct {
    unsigned long  Data1;
    unsigned short Data2;
    unsigned short Data3;
    byte           Data4[8];
} ACGUID;

bool operator==(const ACGUID& guid1, const ACGUID& guid2);
#else
typedef struct _ACGUID {
    unsigned long  Data1;
    unsigned short Data2;
    unsigned short Data3;
    unsigned char  Data4[8];
} ACGUID;

bool operator==(const ACGUID& guid1, const ACGUID& guid2);
#endif
#endif