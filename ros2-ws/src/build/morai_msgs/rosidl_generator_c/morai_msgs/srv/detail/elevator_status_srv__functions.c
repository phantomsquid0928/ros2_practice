// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from morai_msgs:srv/ElevatorStatusSrv.idl
// generated code does not contain a copyright notice
#include "morai_msgs/srv/detail/elevator_status_srv__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"

// Include directives for member types
// Member `empty`
#include "std_msgs/msg/detail/empty__functions.h"

bool
morai_msgs__srv__ElevatorStatusSrv_Request__init(morai_msgs__srv__ElevatorStatusSrv_Request * msg)
{
  if (!msg) {
    return false;
  }
  // empty
  if (!std_msgs__msg__Empty__init(&msg->empty)) {
    morai_msgs__srv__ElevatorStatusSrv_Request__fini(msg);
    return false;
  }
  return true;
}

void
morai_msgs__srv__ElevatorStatusSrv_Request__fini(morai_msgs__srv__ElevatorStatusSrv_Request * msg)
{
  if (!msg) {
    return;
  }
  // empty
  std_msgs__msg__Empty__fini(&msg->empty);
}

bool
morai_msgs__srv__ElevatorStatusSrv_Request__are_equal(const morai_msgs__srv__ElevatorStatusSrv_Request * lhs, const morai_msgs__srv__ElevatorStatusSrv_Request * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // empty
  if (!std_msgs__msg__Empty__are_equal(
      &(lhs->empty), &(rhs->empty)))
  {
    return false;
  }
  return true;
}

bool
morai_msgs__srv__ElevatorStatusSrv_Request__copy(
  const morai_msgs__srv__ElevatorStatusSrv_Request * input,
  morai_msgs__srv__ElevatorStatusSrv_Request * output)
{
  if (!input || !output) {
    return false;
  }
  // empty
  if (!std_msgs__msg__Empty__copy(
      &(input->empty), &(output->empty)))
  {
    return false;
  }
  return true;
}

morai_msgs__srv__ElevatorStatusSrv_Request *
morai_msgs__srv__ElevatorStatusSrv_Request__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  morai_msgs__srv__ElevatorStatusSrv_Request * msg = (morai_msgs__srv__ElevatorStatusSrv_Request *)allocator.allocate(sizeof(morai_msgs__srv__ElevatorStatusSrv_Request), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(morai_msgs__srv__ElevatorStatusSrv_Request));
  bool success = morai_msgs__srv__ElevatorStatusSrv_Request__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
morai_msgs__srv__ElevatorStatusSrv_Request__destroy(morai_msgs__srv__ElevatorStatusSrv_Request * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    morai_msgs__srv__ElevatorStatusSrv_Request__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
morai_msgs__srv__ElevatorStatusSrv_Request__Sequence__init(morai_msgs__srv__ElevatorStatusSrv_Request__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  morai_msgs__srv__ElevatorStatusSrv_Request * data = NULL;

  if (size) {
    data = (morai_msgs__srv__ElevatorStatusSrv_Request *)allocator.zero_allocate(size, sizeof(morai_msgs__srv__ElevatorStatusSrv_Request), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = morai_msgs__srv__ElevatorStatusSrv_Request__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        morai_msgs__srv__ElevatorStatusSrv_Request__fini(&data[i - 1]);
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
morai_msgs__srv__ElevatorStatusSrv_Request__Sequence__fini(morai_msgs__srv__ElevatorStatusSrv_Request__Sequence * array)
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
      morai_msgs__srv__ElevatorStatusSrv_Request__fini(&array->data[i]);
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

morai_msgs__srv__ElevatorStatusSrv_Request__Sequence *
morai_msgs__srv__ElevatorStatusSrv_Request__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  morai_msgs__srv__ElevatorStatusSrv_Request__Sequence * array = (morai_msgs__srv__ElevatorStatusSrv_Request__Sequence *)allocator.allocate(sizeof(morai_msgs__srv__ElevatorStatusSrv_Request__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = morai_msgs__srv__ElevatorStatusSrv_Request__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
morai_msgs__srv__ElevatorStatusSrv_Request__Sequence__destroy(morai_msgs__srv__ElevatorStatusSrv_Request__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    morai_msgs__srv__ElevatorStatusSrv_Request__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
morai_msgs__srv__ElevatorStatusSrv_Request__Sequence__are_equal(const morai_msgs__srv__ElevatorStatusSrv_Request__Sequence * lhs, const morai_msgs__srv__ElevatorStatusSrv_Request__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!morai_msgs__srv__ElevatorStatusSrv_Request__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
morai_msgs__srv__ElevatorStatusSrv_Request__Sequence__copy(
  const morai_msgs__srv__ElevatorStatusSrv_Request__Sequence * input,
  morai_msgs__srv__ElevatorStatusSrv_Request__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(morai_msgs__srv__ElevatorStatusSrv_Request);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    morai_msgs__srv__ElevatorStatusSrv_Request * data =
      (morai_msgs__srv__ElevatorStatusSrv_Request *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!morai_msgs__srv__ElevatorStatusSrv_Request__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          morai_msgs__srv__ElevatorStatusSrv_Request__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!morai_msgs__srv__ElevatorStatusSrv_Request__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}


// Include directives for member types
// Member `header`
#include "std_msgs/msg/detail/header__functions.h"
// Member `time_stamp`
// Member `ev_id`
// Member `door_status`
// Member `source_floor`
// Member `target_floor`
// Member `ev_floor`
// Member `ev_velocity`
#include "rosidl_runtime_c/primitives_sequence_functions.h"

bool
morai_msgs__srv__ElevatorStatusSrv_Response__init(morai_msgs__srv__ElevatorStatusSrv_Response * msg)
{
  if (!msg) {
    return false;
  }
  // header
  if (!std_msgs__msg__Header__init(&msg->header)) {
    morai_msgs__srv__ElevatorStatusSrv_Response__fini(msg);
    return false;
  }
  // time_stamp
  if (!rosidl_runtime_c__double__Sequence__init(&msg->time_stamp, 0)) {
    morai_msgs__srv__ElevatorStatusSrv_Response__fini(msg);
    return false;
  }
  // ev_id
  if (!rosidl_runtime_c__int64__Sequence__init(&msg->ev_id, 0)) {
    morai_msgs__srv__ElevatorStatusSrv_Response__fini(msg);
    return false;
  }
  // door_status
  if (!rosidl_runtime_c__int64__Sequence__init(&msg->door_status, 0)) {
    morai_msgs__srv__ElevatorStatusSrv_Response__fini(msg);
    return false;
  }
  // source_floor
  if (!rosidl_runtime_c__int64__Sequence__init(&msg->source_floor, 0)) {
    morai_msgs__srv__ElevatorStatusSrv_Response__fini(msg);
    return false;
  }
  // target_floor
  if (!rosidl_runtime_c__int64__Sequence__init(&msg->target_floor, 0)) {
    morai_msgs__srv__ElevatorStatusSrv_Response__fini(msg);
    return false;
  }
  // ev_floor
  if (!rosidl_runtime_c__int64__Sequence__init(&msg->ev_floor, 0)) {
    morai_msgs__srv__ElevatorStatusSrv_Response__fini(msg);
    return false;
  }
  // ev_velocity
  if (!rosidl_runtime_c__double__Sequence__init(&msg->ev_velocity, 0)) {
    morai_msgs__srv__ElevatorStatusSrv_Response__fini(msg);
    return false;
  }
  return true;
}

void
morai_msgs__srv__ElevatorStatusSrv_Response__fini(morai_msgs__srv__ElevatorStatusSrv_Response * msg)
{
  if (!msg) {
    return;
  }
  // header
  std_msgs__msg__Header__fini(&msg->header);
  // time_stamp
  rosidl_runtime_c__double__Sequence__fini(&msg->time_stamp);
  // ev_id
  rosidl_runtime_c__int64__Sequence__fini(&msg->ev_id);
  // door_status
  rosidl_runtime_c__int64__Sequence__fini(&msg->door_status);
  // source_floor
  rosidl_runtime_c__int64__Sequence__fini(&msg->source_floor);
  // target_floor
  rosidl_runtime_c__int64__Sequence__fini(&msg->target_floor);
  // ev_floor
  rosidl_runtime_c__int64__Sequence__fini(&msg->ev_floor);
  // ev_velocity
  rosidl_runtime_c__double__Sequence__fini(&msg->ev_velocity);
}

bool
morai_msgs__srv__ElevatorStatusSrv_Response__are_equal(const morai_msgs__srv__ElevatorStatusSrv_Response * lhs, const morai_msgs__srv__ElevatorStatusSrv_Response * rhs)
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
  // time_stamp
  if (!rosidl_runtime_c__double__Sequence__are_equal(
      &(lhs->time_stamp), &(rhs->time_stamp)))
  {
    return false;
  }
  // ev_id
  if (!rosidl_runtime_c__int64__Sequence__are_equal(
      &(lhs->ev_id), &(rhs->ev_id)))
  {
    return false;
  }
  // door_status
  if (!rosidl_runtime_c__int64__Sequence__are_equal(
      &(lhs->door_status), &(rhs->door_status)))
  {
    return false;
  }
  // source_floor
  if (!rosidl_runtime_c__int64__Sequence__are_equal(
      &(lhs->source_floor), &(rhs->source_floor)))
  {
    return false;
  }
  // target_floor
  if (!rosidl_runtime_c__int64__Sequence__are_equal(
      &(lhs->target_floor), &(rhs->target_floor)))
  {
    return false;
  }
  // ev_floor
  if (!rosidl_runtime_c__int64__Sequence__are_equal(
      &(lhs->ev_floor), &(rhs->ev_floor)))
  {
    return false;
  }
  // ev_velocity
  if (!rosidl_runtime_c__double__Sequence__are_equal(
      &(lhs->ev_velocity), &(rhs->ev_velocity)))
  {
    return false;
  }
  return true;
}

bool
morai_msgs__srv__ElevatorStatusSrv_Response__copy(
  const morai_msgs__srv__ElevatorStatusSrv_Response * input,
  morai_msgs__srv__ElevatorStatusSrv_Response * output)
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
  // time_stamp
  if (!rosidl_runtime_c__double__Sequence__copy(
      &(input->time_stamp), &(output->time_stamp)))
  {
    return false;
  }
  // ev_id
  if (!rosidl_runtime_c__int64__Sequence__copy(
      &(input->ev_id), &(output->ev_id)))
  {
    return false;
  }
  // door_status
  if (!rosidl_runtime_c__int64__Sequence__copy(
      &(input->door_status), &(output->door_status)))
  {
    return false;
  }
  // source_floor
  if (!rosidl_runtime_c__int64__Sequence__copy(
      &(input->source_floor), &(output->source_floor)))
  {
    return false;
  }
  // target_floor
  if (!rosidl_runtime_c__int64__Sequence__copy(
      &(input->target_floor), &(output->target_floor)))
  {
    return false;
  }
  // ev_floor
  if (!rosidl_runtime_c__int64__Sequence__copy(
      &(input->ev_floor), &(output->ev_floor)))
  {
    return false;
  }
  // ev_velocity
  if (!rosidl_runtime_c__double__Sequence__copy(
      &(input->ev_velocity), &(output->ev_velocity)))
  {
    return false;
  }
  return true;
}

morai_msgs__srv__ElevatorStatusSrv_Response *
morai_msgs__srv__ElevatorStatusSrv_Response__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  morai_msgs__srv__ElevatorStatusSrv_Response * msg = (morai_msgs__srv__ElevatorStatusSrv_Response *)allocator.allocate(sizeof(morai_msgs__srv__ElevatorStatusSrv_Response), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(morai_msgs__srv__ElevatorStatusSrv_Response));
  bool success = morai_msgs__srv__ElevatorStatusSrv_Response__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
morai_msgs__srv__ElevatorStatusSrv_Response__destroy(morai_msgs__srv__ElevatorStatusSrv_Response * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    morai_msgs__srv__ElevatorStatusSrv_Response__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
morai_msgs__srv__ElevatorStatusSrv_Response__Sequence__init(morai_msgs__srv__ElevatorStatusSrv_Response__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  morai_msgs__srv__ElevatorStatusSrv_Response * data = NULL;

  if (size) {
    data = (morai_msgs__srv__ElevatorStatusSrv_Response *)allocator.zero_allocate(size, sizeof(morai_msgs__srv__ElevatorStatusSrv_Response), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = morai_msgs__srv__ElevatorStatusSrv_Response__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        morai_msgs__srv__ElevatorStatusSrv_Response__fini(&data[i - 1]);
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
morai_msgs__srv__ElevatorStatusSrv_Response__Sequence__fini(morai_msgs__srv__ElevatorStatusSrv_Response__Sequence * array)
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
      morai_msgs__srv__ElevatorStatusSrv_Response__fini(&array->data[i]);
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

morai_msgs__srv__ElevatorStatusSrv_Response__Sequence *
morai_msgs__srv__ElevatorStatusSrv_Response__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  morai_msgs__srv__ElevatorStatusSrv_Response__Sequence * array = (morai_msgs__srv__ElevatorStatusSrv_Response__Sequence *)allocator.allocate(sizeof(morai_msgs__srv__ElevatorStatusSrv_Response__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = morai_msgs__srv__ElevatorStatusSrv_Response__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
morai_msgs__srv__ElevatorStatusSrv_Response__Sequence__destroy(morai_msgs__srv__ElevatorStatusSrv_Response__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    morai_msgs__srv__ElevatorStatusSrv_Response__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
morai_msgs__srv__ElevatorStatusSrv_Response__Sequence__are_equal(const morai_msgs__srv__ElevatorStatusSrv_Response__Sequence * lhs, const morai_msgs__srv__ElevatorStatusSrv_Response__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!morai_msgs__srv__ElevatorStatusSrv_Response__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
morai_msgs__srv__ElevatorStatusSrv_Response__Sequence__copy(
  const morai_msgs__srv__ElevatorStatusSrv_Response__Sequence * input,
  morai_msgs__srv__ElevatorStatusSrv_Response__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(morai_msgs__srv__ElevatorStatusSrv_Response);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    morai_msgs__srv__ElevatorStatusSrv_Response * data =
      (morai_msgs__srv__ElevatorStatusSrv_Response *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!morai_msgs__srv__ElevatorStatusSrv_Response__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          morai_msgs__srv__ElevatorStatusSrv_Response__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!morai_msgs__srv__ElevatorStatusSrv_Response__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
