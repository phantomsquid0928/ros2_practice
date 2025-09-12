// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from morai_msgs:msg/ElevatorCtrlCmd.idl
// generated code does not contain a copyright notice
#include "morai_msgs/msg/detail/elevator_ctrl_cmd__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


// Include directives for member types
// Member `header`
#include "std_msgs/msg/detail/header__functions.h"

bool
morai_msgs__msg__ElevatorCtrlCmd__init(morai_msgs__msg__ElevatorCtrlCmd * msg)
{
  if (!msg) {
    return false;
  }
  // header
  if (!std_msgs__msg__Header__init(&msg->header)) {
    morai_msgs__msg__ElevatorCtrlCmd__fini(msg);
    return false;
  }
  // ev_id
  // door_open_signal
  // door_close_signal
  // source_floor_control_signal
  // target_floor_control_signal
  // source_floor
  // target_floor
  // departure_acceleration
  // arrival_acceleration
  // target_velocity
  return true;
}

void
morai_msgs__msg__ElevatorCtrlCmd__fini(morai_msgs__msg__ElevatorCtrlCmd * msg)
{
  if (!msg) {
    return;
  }
  // header
  std_msgs__msg__Header__fini(&msg->header);
  // ev_id
  // door_open_signal
  // door_close_signal
  // source_floor_control_signal
  // target_floor_control_signal
  // source_floor
  // target_floor
  // departure_acceleration
  // arrival_acceleration
  // target_velocity
}

bool
morai_msgs__msg__ElevatorCtrlCmd__are_equal(const morai_msgs__msg__ElevatorCtrlCmd * lhs, const morai_msgs__msg__ElevatorCtrlCmd * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // header
  if (!std_msgs__msg__Header__are_equal(
      &(lhs->header), &(rhs->header)))
  {
    return false;
  }
  // ev_id
  if (lhs->ev_id != rhs->ev_id) {
    return false;
  }
  // door_open_signal
  if (lhs->door_open_signal != rhs->door_open_signal) {
    return false;
  }
  // door_close_signal
  if (lhs->door_close_signal != rhs->door_close_signal) {
    return false;
  }
  // source_floor_control_signal
  if (lhs->source_floor_control_signal != rhs->source_floor_control_signal) {
    return false;
  }
  // target_floor_control_signal
  if (lhs->target_floor_control_signal != rhs->target_floor_control_signal) {
    return false;
  }
  // source_floor
  if (lhs->source_floor != rhs->source_floor) {
    return false;
  }
  // target_floor
  if (lhs->target_floor != rhs->target_floor) {
    return false;
  }
  // departure_acceleration
  if (lhs->departure_acceleration != rhs->departure_acceleration) {
    return false;
  }
  // arrival_acceleration
  if (lhs->arrival_acceleration != rhs->arrival_acceleration) {
    return false;
  }
  // target_velocity
  if (lhs->target_velocity != rhs->target_velocity) {
    return false;
  }
  return true;
}

bool
morai_msgs__msg__ElevatorCtrlCmd__copy(
  const morai_msgs__msg__ElevatorCtrlCmd * input,
  morai_msgs__msg__ElevatorCtrlCmd * output)
{
  if (!input || !output) {
    return false;
  }
  // header
  if (!std_msgs__msg__Header__copy(
      &(input->header), &(output->header)))
  {
    return false;
  }
  // ev_id
  output->ev_id = input->ev_id;
  // door_open_signal
  output->door_open_signal = input->door_open_signal;
  // door_close_signal
  output->door_close_signal = input->door_close_signal;
  // source_floor_control_signal
  output->source_floor_control_signal = input->source_floor_control_signal;
  // target_floor_control_signal
  output->target_floor_control_signal = input->target_floor_control_signal;
  // source_floor
  output->source_floor = input->source_floor;
  // target_floor
  output->target_floor = input->target_floor;
  // departure_acceleration
  output->departure_acceleration = input->departure_acceleration;
  // arrival_acceleration
  output->arrival_acceleration = input->arrival_acceleration;
  // target_velocity
  output->target_velocity = input->target_velocity;
  return true;
}

morai_msgs__msg__ElevatorCtrlCmd *
morai_msgs__msg__ElevatorCtrlCmd__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  morai_msgs__msg__ElevatorCtrlCmd * msg = (morai_msgs__msg__ElevatorCtrlCmd *)allocator.allocate(sizeof(morai_msgs__msg__ElevatorCtrlCmd), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(morai_msgs__msg__ElevatorCtrlCmd));
  bool success = morai_msgs__msg__ElevatorCtrlCmd__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
morai_msgs__msg__ElevatorCtrlCmd__destroy(morai_msgs__msg__ElevatorCtrlCmd * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    morai_msgs__msg__ElevatorCtrlCmd__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
morai_msgs__msg__ElevatorCtrlCmd__Sequence__init(morai_msgs__msg__ElevatorCtrlCmd__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  morai_msgs__msg__ElevatorCtrlCmd * data = NULL;

  if (size) {
    data = (morai_msgs__msg__ElevatorCtrlCmd *)allocator.zero_allocate(size, sizeof(morai_msgs__msg__ElevatorCtrlCmd), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = morai_msgs__msg__ElevatorCtrlCmd__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        morai_msgs__msg__ElevatorCtrlCmd__fini(&data[i - 1]);
      }
      allocator.deallocate(data, allocator.state);
      return false;
    }
  }
  array->data = data;
  array->size = size;
  array->capacity = size;
  return true;
}

void
morai_msgs__msg__ElevatorCtrlCmd__Sequence__fini(morai_msgs__msg__ElevatorCtrlCmd__Sequence * array)
{
  if (!array) {
    return;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();

  if (array->data) {
    // ensure that data and capacity values are consistent
    assert(array->capacity > 0);
    // finalize all array elements
    for (size_t i = 0; i < array->capacity; ++i) {
      morai_msgs__msg__ElevatorCtrlCmd__fini(&array->data[i]);
    }
    allocator.deallocate(array->data, allocator.state);
    array->data = NULL;
    array->size = 0;
    array->capacity = 0;
  } else {
    // ensure that data, size, and capacity values are consistent
    assert(0 == array->size);
    assert(0 == array->capacity);
  }
}

morai_msgs__msg__ElevatorCtrlCmd__Sequence *
morai_msgs__msg__ElevatorCtrlCmd__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  morai_msgs__msg__ElevatorCtrlCmd__Sequence * array = (morai_msgs__msg__ElevatorCtrlCmd__Sequence *)allocator.allocate(sizeof(morai_msgs__msg__ElevatorCtrlCmd__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = morai_msgs__msg__ElevatorCtrlCmd__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
morai_msgs__msg__ElevatorCtrlCmd__Sequence__destroy(morai_msgs__msg__ElevatorCtrlCmd__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    morai_msgs__msg__ElevatorCtrlCmd__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
morai_msgs__msg__ElevatorCtrlCmd__Sequence__are_equal(const morai_msgs__msg__ElevatorCtrlCmd__Sequence * lhs, const morai_msgs__msg__ElevatorCtrlCmd__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!morai_msgs__msg__ElevatorCtrlCmd__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
morai_msgs__msg__ElevatorCtrlCmd__Sequence__copy(
  const morai_msgs__msg__ElevatorCtrlCmd__Sequence * input,
  morai_msgs__msg__ElevatorCtrlCmd__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(morai_msgs__msg__ElevatorCtrlCmd);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    morai_msgs__msg__ElevatorCtrlCmd * data =
      (morai_msgs__msg__ElevatorCtrlCmd *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!morai_msgs__msg__ElevatorCtrlCmd__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          morai_msgs__msg__ElevatorCtrlCmd__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!morai_msgs__msg__ElevatorCtrlCmd__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
