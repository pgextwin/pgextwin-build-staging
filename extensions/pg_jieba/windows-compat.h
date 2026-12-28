/* pgextwin Windows candidate compatibility header, force-included ahead of
 * the unmodified upstream pg_jieba.cpp when compiling with MSVC.
 *
 * 1. Define NOMINMAX before Windows headers (pulled in via postgres.h) so
 *    min/max macros do not break C++ std::min / std::numeric_limits::min().
 * 2. Pre-include cppjieba/Jieba.hpp (and its C++ STL and limonp header
 *    dependencies) ahead of postgres.h so PostgreSQL's Win32 C compatibility
 *    macros (open, stat, vsnprintf, ERROR, etc.) do not collide with MSVC C++
 *    standard library headers (<fstream>, <cstdio>, <locale>) or cppjieba/limonp.
 * 3. Undefine limonp's convenience macro `print` afterwards so it cannot
 *    collide with PostgreSQL headers.
 *
 * No upstream file is modified. */
#pragma once
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include "cppjieba/Jieba.hpp"
#ifdef print
#undef print
#endif
