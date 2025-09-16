// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from morai_msgs:msg/SpeedGateCtrlCmd.idl
// generated code does not contain a copyright notice

#ifndef MORAI_MSGS__MSG__DETAIL__SPEED_GATE_CTRL_CMD__STRUCT_H_
#define MORAI_MSGS__MSG__DETAIL__SPEED_GATE_CTRL_CMD__STRUCT_H_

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
// Member 'id'
// Member 'open_signal'
// Member 'close_signal'
#include "rosidl_runtime_c/primitives_sequence.h"

/// Struct defined in msg/SpeedGateCtrlCmd in the package morai_msgs.
typedef struct morai_msgs__msg__SpeedGateCtrlCmd
{
  std_msgs__msg__Header header;
  rosidl_runtime_c__int32__Sequence id;
  rosidl_runtime_c__int32__Sequence open_signal;
  rosidl_runtime_c__int32__Sequence close_signal;
} morai_msgs__msg__SpeedGateCtrlCmd;

// Struct for a sequence of morai_msgs__msg__SpeedGateCtrlCmd.
typedef struct morai_msgs__msg__SpeedGateCtrlCmd__Sequence
{
  morai_msgs__msg__SpeedGateCtrlCmd * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} morai_msgs__msg__SpeedGateCtrlCmd__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // MORAI_MSGS__MSG__DETAIL__SPEED_GATE_CTRL_CMD__STRUCT_H_
