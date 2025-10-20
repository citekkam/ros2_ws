#----------------------------------------------------------------
# Generated CMake target import file.
#----------------------------------------------------------------

# Commands may need to know the format version.
set(CMAKE_IMPORT_FILE_VERSION 1)

# Import target "mrs_llcp_ros::MrsLlcpRos_Llcp" for configuration ""
set_property(TARGET mrs_llcp_ros::MrsLlcpRos_Llcp APPEND PROPERTY IMPORTED_CONFIGURATIONS NOCONFIG)
set_target_properties(mrs_llcp_ros::MrsLlcpRos_Llcp PROPERTIES
  IMPORTED_LOCATION_NOCONFIG "${_IMPORT_PREFIX}/lib/libMrsLlcpRos_Llcp.so"
  IMPORTED_SONAME_NOCONFIG "libMrsLlcpRos_Llcp.so"
  )

list(APPEND _cmake_import_check_targets mrs_llcp_ros::MrsLlcpRos_Llcp )
list(APPEND _cmake_import_check_files_for_mrs_llcp_ros::MrsLlcpRos_Llcp "${_IMPORT_PREFIX}/lib/libMrsLlcpRos_Llcp.so" )

# Commands beyond this point should not need to know the version.
set(CMAKE_IMPORT_FILE_VERSION)
