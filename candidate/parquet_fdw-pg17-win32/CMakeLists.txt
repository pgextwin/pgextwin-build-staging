cmake_minimum_required(VERSION 3.24)
project(parquet_fdw_pg17_probe LANGUAGES C CXX)
if(NOT MSVC OR NOT CMAKE_SIZEOF_VOID_P EQUAL 8)
  message(FATAL_ERROR "PG17 x64 MSVC probe only")
endif()
if(NOT IS_DIRECTORY "${PG_ROOT}/include/server" OR NOT IS_DIRECTORY "${UPSTREAM_ROOT}/src")
  message(FATAL_ERROR "Expected isolated PG17 SDK and exact upstream tree")
endif()
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_MSVC_RUNTIME_LIBRARY MultiThreadedDLL)
set(CMAKE_RUNTIME_OUTPUT_DIRECTORY_RELEASE "${CMAKE_BINARY_DIR}/bin")
set(CMAKE_LIBRARY_OUTPUT_DIRECTORY_RELEASE "${CMAKE_BINARY_DIR}/bin")
find_package(Arrow 17.0.0 EXACT CONFIG REQUIRED)
find_package(Parquet 17.0.0 EXACT CONFIG REQUIRED)
if(NOT TARGET Arrow::arrow_shared OR NOT TARGET Parquet::parquet_shared)
  message(FATAL_ERROR "Pinned dynamic Arrow/Parquet imports missing")
endif()
add_library(parquet_fdw MODULE
  "${UPSTREAM_ROOT}/src/common.cpp"
  "${UPSTREAM_ROOT}/src/reader.cpp"
  "${UPSTREAM_ROOT}/src/exec_state.cpp"
  "${UPSTREAM_ROOT}/src/parquet_impl.cpp"
  "${UPSTREAM_ROOT}/src/parquet_fdw.c")
set_target_properties(parquet_fdw PROPERTIES PREFIX "" OUTPUT_NAME parquet_fdw)
target_include_directories(parquet_fdw PRIVATE
  "${PG_ROOT}/include/server/port/win32_msvc"
  "${PG_ROOT}/include/server/port/win32"
  "${PG_ROOT}/include/server"
  "${PG_ROOT}/include")
target_compile_definitions(parquet_fdw PRIVATE WIN32 NOMINMAX _CRT_SECURE_NO_WARNINGS)
target_compile_options(parquet_fdw PRIVATE /utf-8 $<$<COMPILE_LANGUAGE:CXX>:/EHsc>)
target_link_libraries(parquet_fdw PRIVATE "${PG_ROOT}/lib/postgres.lib" Arrow::arrow_shared Parquet::parquet_shared)
add_executable(parquet_fixture fixture.cpp)
target_compile_definitions(parquet_fixture PRIVATE NOMINMAX)
target_compile_options(parquet_fixture PRIVATE /utf-8 /EHsc)
target_link_libraries(parquet_fixture PRIVATE Arrow::arrow_shared Parquet::parquet_shared)
