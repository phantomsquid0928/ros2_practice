// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from morai_msgs:srv/ElevatorStatusSrv.idl
// generated code does not contain a copyright notice

#ifndef MORAI_MSGS__SRV__DETAIL__ELEVATOR_STATUS_SRV__STRUCT_H_
#define MORAI_MSGS__SRV__DETAIL__ELEVATOR_STATUS_SRV__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

// Include directives for member types
// Member 'empty'
#include "std_msgs/msg/detail/empty__struct.h"

/// Struct defined in srv/ElevatorStatusSrv in the package morai_msgs.
typedef struct morai_msgs__srv__ElevatorStatusSrv_Request
{
  std_msgs__msg__Empty empty;
} morai_msgs__srv__ElevatorStatusSrv_Request;

// Struct for a sequence of morai_msgs__srv__ElevatorStatusSrv_Request.
typedef struct morai_msgs__srv__ElevatorStatusSrv_Request__Sequence
{
  morai_msgs__srv__ElevatorStatusSrv_Request * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} morai_msgs__srv__ElevatorStatusSrv_Request__Sequence;


// Constants defined in the message

// Include directives for member types
// Member 'header'
#include "std_msgs/msg/detail/header__struct.h"
// Member 'time_stamp'
// Member 'ev_id'
// Member 'door_status'
// Member 'source_floor'
// Member 'target_floor'
// Member 'ev_floor'
// Member 'ev_velocity'
#include "rosidl_runtime_c/primitives_sequence.h"

/// Struct defined in srv/ElevatorStatusSrv in the package morai_msgs.
typedef struct morai_msgs__srv__ElevatorStatusSrv_Response
{
  std_msgs__msg__Header header;
  rosidl_runtime_c__double__Sequence time_stamp;
  rosidl_runtime_c__int64__Sequence ev_id;
  rosidl_runtime_c__int64__Sequence door_status;
  rosidl_runtime_c__int64__Sequence source_floor;
  rosidl_runtime_c__int64__Sequence target_floor;
  rosidl_runtime_c__int64__Sequence ev_floor;
  rosidl_runtime_c__double__Sequence ev_velocity;
} morai_msgs__srv__ElevatorStatusSrv_Response;

// Struct for a sequence of morai_msgs__srv__ElevatorStatusSrv_Response.
typedef struct morai_msgs__srv__ElevatorStatusSrv_Response__Sequence
{
  morai_msgs__srv__ElevatorStatusSrv_Response * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} morai_msgs__srv__ElevatorStatusSrv_Response__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // MORAI_MSGS__SRV__DETAIL__ELEVATOR_STATUS_SRV__STRUCT_H_
