// generated from rosidl_generator_c/resource/idl__functions.h.em
// with input from morai_msgs:msg/ElevatorCtrlCmd.idl
// generated code does not contain a copyright notice

#ifndef MORAI_MSGS__MSG__DETAIL__ELEVATOR_CTRL_CMD__FUNCTIONS_H_
#define MORAI_MSGS__MSG__DETAIL__ELEVATOR_CTRL_CMD__FUNCTIONS_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stdlib.h>

#include "rosidl_runtime_c/visibility_control.h"
#include "morai_msgs/msg/rosidl_generator_c__visibility_control.h"

#include "morai_msgs/msg/detail/elevator_ctrl_cmd__struct.h"

/// Initialize msg/ElevatorCtrlCmd message.
/**
 * If the init function is called twice for the same message without
 * calling fini inbetween previously allocated memory will be leaked.
 * \param[in,out] msg The previously allocated message pointer.
 * Fields without a default value will not be initialized by this function.
 * You might want to call memset(msg, 0, sizeof(
 * morai_msgs__msg__ElevatorCtrlCmd
 * )) before or use
 * morai_msgs__msg__ElevatorCtrlCmd__create()
 * to allocate and initialize the message.
 * \return true if initialization was successful, otherwise false
 */
ROSIDL_GENERATOR_C_PUBLIC_morai_msgs
bool
morai_msgs__msg__ElevatorCtrlCmd__init(morai_msgs__msg__ElevatorCtrlCmd * msg);

/// Finalize msg/ElevatorCtrlCmd message.
/**
 * \param[in,out] msg The allocated message pointer.
 */
ROSIDL_GENERATOR_C_PUBLIC_morai_msgs
void
morai_msgs__msg__ElevatorCtrlCmd__fini(morai_msgs__msg__ElevatorCtrlCmd * msg);

/// Create msg/ElevatorCtrlCmd message.
/**
 * It allocates the memory for the message, sets the memory to zero, and
 * calls
 * morai_msgs__msg__ElevatorCtrlCmd__init().
 * \return The pointer to the initialized message if successful,
 * otherwise NULL
 */
ROSIDL_GENERATOR_C_PUBLIC_morai_msgs
morai_msgs__msg__ElevatorCtrlCmd *
morai_msgs__msg__ElevatorCtrlCmd__create();

/// Destroy msg/ElevatorCtrlCmd message.
/**
 * It calls
 * morai_msgs__msg__ElevatorCtrlCmd__fini()
 * and frees the memory of the message.
 * \param[in,out] msg The allocated message pointer.
 */
ROSIDL_GENERATOR_C_PUBLIC_morai_msgs
void
morai_msgs__msg__ElevatorCtrlCmd__destroy(morai_msgs__msg__ElevatorCtrlCmd * msg);

/// Check for msg/ElevatorCtrlCmd message equality.
/**
 * \param[in] lhs The message on the left hand size of the equality operator.
 * \param[in] rhs The message on the right hand size of the equality operator.
 * \return true if messages are equal, otherwise false.
 */
ROSIDL_GENERATOR_C_PUBLIC_morai_msgs
bool
morai_msgs__msg__ElevatorCtrlCmd__are_equal(const morai_msgs__msg__ElevatorCtrlCmd * lhs, const morai_msgs__msg__ElevatorCtrlCmd * rhs);

/// Copy a msg/ElevatorCtrlCmd message.
/**
 * This functions performs a deep copy, as opposed to the shallow copy that
 * plain assignment yields.
 *
 * \param[in] input The source message pointer.
 * \param[out] output The target message pointer, which must
 *   have been initialized before calling this function.
 * \return true if successful, or false if either pointer is null
 *   or memory allocation fails.
 */
ROSIDL_GENERATOR_C_PUBLIC_morai_msgs
bool
morai_msgs__msg__ElevatorCtrlCmd__copy(
  const morai_msgs__msg__ElevatorCtrlCmd * input,
  morai_msgs__msg__ElevatorCtrlCmd * output);

/// Initialize array of msg/ElevatorCtrlCmd messages.
/**
 * It allocates the memory for the number of elements and calls
 * morai_msgs__msg__ElevatorCtrlCmd__init()
 * for each element of the array.
 * \param[in,out] array The allocated array pointer.
 * \param[in] size The size / capacity of the array.
 * \return true if initialization was successful, otherwise false
 * If the array pointer is valid and the size is zero it is guaranteed
 # to return true.
 */
ROSIDL_GENERATOR_C_PUBLIC_morai_msgs
bool
morai_msgs__msg__ElevatorCtrlCmd__Sequence__init(morai_msgs__msg__ElevatorCtrlCmd__Sequence * array, size_t size);

/// Finalize array of msg/ElevatorCtrlCmd messages.
/**
 * It calls
 * morai_msgs__msg__ElevatorCtrlCmd__fini()
 * for each element of the array and frees the memory for the number of
 * elements.
 * \param[in,out] array The initialized array pointer.
 */
ROSIDL_GENERATOR_C_PUBLIC_morai_msgs
void
morai_msgs__msg__ElevatorCtrlCmd__Sequence__fini(morai_msgs__msg__ElevatorCtrlCmd__Sequence * array);

/// Create array of msg/ElevatorCtrlCmd messages.
/**
 * It allocates the memory for the array and calls
 * morai_msgs__msg__ElevatorCtrlCmd__Sequence__init().
 * \param[in] size The size / capacity of the array.
 * \return The pointer to the initialized array if successful, otherwise NULL
 */
ROSIDL_GENERATOR_C_PUBLIC_morai_msgs
morai_msgs__msg__ElevatorCtrlCmd__Sequence *
morai_msgs__msg__ElevatorCtrlCmd__Sequence__create(size_t size);

/// Destroy array of msg/ElevatorCtrlCmd messages.
/**
 * It calls
 * morai_msgs__msg__ElevatorCtrlCmd__Sequence__fini()
 * on the array,
 * and frees the memory of the array.
 * \param[in,out] array The initialized array pointer.
 */
ROSIDL_GENERATOR_C_PUBLIC_morai_msgs
void
morai_msgs__msg__ElevatorCtrlCmd__Sequence__destroy(morai_msgs__msg__ElevatorCtrlCmd__Sequence * array);

/// Check for msg/ElevatorCtrlCmd message array equality.
/**
 * \param[in] lhs The message array on the left hand size of the equality operator.
 * \param[in] rhs The message array on the right hand size of the equality operator.
 * \return true if message arrays are equal in size and content, otherwise false.
 */
ROSIDL_GENERATOR_C_PUBLIC_morai_msgs
bool
morai_msgs__msg__ElevatorCtrlCmd__Sequence__are_equal(const morai_msgs__msg__ElevatorCtrlCmd__Sequence * lhs, const morai_msgs__msg__ElevatorCtrlCmd__Sequence * rhs);

/// Copy an array of msg/ElevatorCtrlCmd messages.
/**
 * This functions performs a deep copy, as opposed to the shallow copy that
 * plain assignment yields.
 *
 * \param[in] input The source array pointer.
 * \param[out] output The target array pointer, which must
 *   have been initialized before calling this function.
 * \return true if successful, or false if either pointer
 *   is null or memory allocation fails.
 */
ROSIDL_GENERATOR_C_PUBLIC_morai_msgs
bool
morai_msgs__msg__ElevatorCtrlCmd__Sequence__copy(
  const morai_msgs__msg__ElevatorCtrlCmd__Sequence * input,
  morai_msgs__msg__ElevatorCtrlCmd__Sequence * output);

#ifdef __cplusplus
}
#endif

#endif  // MORAI_MSGS__MSG__DETAIL__ELEVATOR_CTRL_CMD__FUNCTIONS_H_
