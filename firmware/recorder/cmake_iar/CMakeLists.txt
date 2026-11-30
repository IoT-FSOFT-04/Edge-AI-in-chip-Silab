# Define minimal required version of CMake.
cmake_minimum_required(VERSION "3.25")

# Project definition
project(
	kws_dataset_recorder_efr32mg26
	VERSION 1.0
	LANGUAGES C CXX ASM
)

# Include the definition of the slc_kws_dataset_recorder_efr32mg26 target,
# which contains the content of the SLC project
include(kws_dataset_recorder_efr32mg26.cmake)

add_executable(kws_dataset_recorder_efr32mg26
    # Add additional sources here
)

target_include_directories(kws_dataset_recorder_efr32mg26 PUBLIC
    # Add additional include paths here
)

target_compile_definitions(kws_dataset_recorder_efr32mg26 PUBLIC
    # Add additional macros here
)

target_compile_options(kws_dataset_recorder_efr32mg26 PUBLIC
    # Set additional compiler flags here
)

target_link_options(kws_dataset_recorder_efr32mg26 PUBLIC
    # Set additional linker flags here
)

# Link with the content defined in the SLC project
target_link_libraries(kws_dataset_recorder_efr32mg26 PRIVATE
    slc
)

# Include managed project content if available
include(kws_dataset_recorder_efr32mg26_project.cmake OPTIONAL RESULT_VARIABLE managed_project)
if(managed_project)
    message(STATUS "Using managed project content from ${managed_project}")
endif()

# Force the gcc linker command
set_target_properties(kws_dataset_recorder_efr32mg26 PROPERTIES LINKER_LANGUAGE C)

# Create .bin, .hex and .s37 artifacts after building the project
add_custom_command(TARGET kws_dataset_recorder_efr32mg26
    POST_BUILD
    COMMAND ${CMAKE_OBJCOPY} ${OBJCOPY_SREC_CMD} "$<TARGET_FILE:kws_dataset_recorder_efr32mg26>" "$<TARGET_FILE_DIR:kws_dataset_recorder_efr32mg26>/$<TARGET_FILE_BASE_NAME:kws_dataset_recorder_efr32mg26>.s37"
    COMMAND ${CMAKE_OBJCOPY} ${OBJCOPY_IHEX_CMD} "$<TARGET_FILE:kws_dataset_recorder_efr32mg26>" "$<TARGET_FILE_DIR:kws_dataset_recorder_efr32mg26>/$<TARGET_FILE_BASE_NAME:kws_dataset_recorder_efr32mg26>.hex"
    COMMAND ${CMAKE_OBJCOPY} ${OBJCOPY_BIN_CMD}  "$<TARGET_FILE:kws_dataset_recorder_efr32mg26>" "$<TARGET_FILE_DIR:kws_dataset_recorder_efr32mg26>/$<TARGET_FILE_BASE_NAME:kws_dataset_recorder_efr32mg26>.bin" 
)

# Run post-build pipeline to perform additional post-processing
if(post_build_command)
add_custom_command(TARGET kws_dataset_recorder_efr32mg26
    POST_BUILD
    WORKING_DIRECTORY ${CMAKE_CURRENT_LIST_DIR}/..
    COMMAND ${post_build_command}
)
endif()