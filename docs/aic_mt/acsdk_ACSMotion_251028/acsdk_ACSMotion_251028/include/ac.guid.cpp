#include "ac.guid.h"
#include <iostream>
#include <cstring>

bool operator==(const ACGUID& guid1, const ACGUID& guid2) {
    return guid1.Data1 == guid2.Data1 &&
        guid1.Data2 == guid2.Data2 &&
        guid1.Data3 == guid2.Data3 &&
        std::memcmp(guid1.Data4, guid2.Data4, sizeof(guid1.Data4)) == 0;
}