/* pgextwin Windows candidate compatibility header, force-included ahead of
 * the unmodified upstream pgAgent C++ sources when compiling with MSVC.
 *
 * Upstream include/pgAgent.h tests `#if BOOST_OS_WINDOWS` before including
 * any Boost header, and relies on Boost headers transitively defining
 * BOOST_OS_WINDOWS afterwards. Including <winsock2.h>, <windows.h> (with
 * WIN32_LEAN_AND_MEAN to avoid winsock.h/winsock2.h conflicts with
 * Boost.Asio), and <boost/predef/os/windows.h> up front guarantees
 * consistent Windows detection with modern Boost and MSVC without
 * modifying any upstream source file. */
#pragma once
#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#include <winsock2.h>
#include <windows.h>
#include <boost/predef/os/windows.h>
