// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from morai_msgs:msg/ElevatorCtrlCmd.idl
// generated code does not contain a copyright notice

#ifndef MORAI_MSGS__MSG__DETAIL__ELEVATOR_CTRL_CMD__STRUCT_H_
#define MORAI_MSGS__MSG__DETAIL__ELEVATOR_CTRL_CMD__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

// Include directives for member types
// Member 'header'
#include "std_msgs/msg/detail/header__struct.h"

/// Struct defined in msg/ElevatorCtrlCmd in the package morai_msgs.
typedef struct morai_msgs__msg__ElevatorCtrlCmd
{
  std_msgs__msg__Header header;
  int64_t ev_id;
  bool door_open_signal;
  bool door_close_signal;
  bool source_floor_control_signal;
  bool target_floor_control_signal;
  int64_t source_floor;
  int64_t target_floor;
  double departure_acceleration;
  double arrival_acceleration;
  double target_velocity;
} morai_msgs__msg__ElevatorCtrlCmd;

// Struct for a sequence of morai_msgs__msg__ElevatorCtrlCmd.
typedef struct morai_msgs__msg__ElevatorCtrlCmd__Sequence
{
  morai_msgs__msg__ElevatorCtrlCmd * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} morai_msgs__msg__ElevatorCtrlCmd__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // MORAI_MSGS__MSG__DETAIL__ELEVATOR_CTRL_CMD__STRUCT_H_
