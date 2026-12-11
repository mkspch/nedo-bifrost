#pragma once

#if defined(_WIN32)
    #if defined(NEDO_OPS_BUILD_DLL)
        #define NEDO_OPS_DECL __declspec(dllexport)
    #else
        #define NEDO_OPS_DECL __declspec(dllimport)
    #endif
#else
    #define NEDO_OPS_DECL __attribute__((visibility("default")))
#endif
