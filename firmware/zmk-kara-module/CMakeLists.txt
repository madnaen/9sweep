cmake_minimum_required(VERSION 3.20)

if(CONFIG_NINESWEEP_KARA_GUARD)
  zephyr_include_directories(include)
  target_sources(app PRIVATE src/kara_guard.c)
endif()
