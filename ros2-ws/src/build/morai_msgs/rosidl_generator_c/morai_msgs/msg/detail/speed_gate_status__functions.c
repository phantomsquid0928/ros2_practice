// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from morai_msgs:msg/SpeedGateStatus.idl
// generated code does not contain a copyright notice
#include "morai_msgs/msg/detail/speed_gate_status__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


// Include directives for member types
// Member `header`
#include "std_msgs/msg/detail/header__functions.h"
// Member `id`
// Member `status`
#include "rosidl_runtime_c/primitives_sequence_functions.h"

bool
morai_msgs__msg__SpeedGateStatus__init(morai_msgs__msg__SpeedGateStatus * msg)
{
  if (!msg) {
    return false;
  }
  // header
  if (!std_msgs__msg__Header__init(&msg->header)) {
    morai_msgs__msg__SpeedGateStatus__fini(msg);
    return false;
  }
  // id
  if (!rosidl_runtime_c__int32__Sequence__init(&msg->id, 0)) {
    morai_msgs__msg__SpeedGateStatus__fini(msg);
    return false;
  }
  // status
  if (!rosidl_runtime_c__int32__Sequence__init(&msg->status, 0)) {
    morai_msgs__msg__SpeedGateStatus__fini(msg);
    return false;
  }
  return true;
}

void
morai_msgs__msg__SpeedGateStatus__fini(morai_msgs__msg__SpeedGateStatus * msg)
{
  if (!msg) {
    return;
  }
  // header
  std_msgs__msg__Header__fini(&msg->header);
  // id
  rosidl_runtime_c__int32__Sequence__fini(&msg->id);
  // status
  rosidl_runtime_c__int32__Sequence__fini(&msg->status);
}

bool
morai_msgs__msg__SpeedGateStatus__are_equal(const morai_msgs__msg__SpeedGateStatus * lhs, const morai_msgs__msg__SpeedGateStatus * rhs)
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
  // id
  if (!rosidl_runtime_c__int32__Sequence__are_equal(
      &(lhs->id), &(rhs->id)))
  {
    return false;
  }
  // status
  if (!rosidl_runtime_c__int32__Sequence__are_equal(
      &(lhs->status), &(rhs->status)))
  {
    return false;
  }
  return true;
}

bool
morai_msgs__msg__SpeedGateStatus__copy(
  const morai_msgs__msg__SpeedGateStatus * input,
  morai_msgs__msg__SpeedGateStatus * output)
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
  // id
  if (!rosidl_runtime_c__int32__Sequence__copy(
      &(input->id), &(output->id)))
  {
    return false;
  }
  // status
  if (!rosidl_runtime_c__int32__Sequence__copy(
      &(input->status), &(output->status)))
  {
    return false;
  }
  return true;
}

morai_msgs__msg__SpeedGateStatus *
morai_msgs__msg__SpeedGateStatus__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  morai_msgs__msg__SpeedGateStatus * msg = (morai_msgs__msg__SpeedGateStatus *)allocator.allocate(sizeof(morai_msgs__msg__SpeedGateStatus), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(morai_msgs__msg__SpeedGateStatus));
  bool success = morai_msgs__msg__SpeedGateStatus__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
morai_msgs__msg__SpeedGateStatus__destroy(morai_msgs__msg__SpeedGateStatus * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    morai_msgs__msg__SpeedGateStatus__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
morai_msgs__msg__SpeedGateStatus__Sequence__init(morai_msgs__msg__SpeedGateStatus__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  morai_msgs__msg__SpeedGateStatus * data = NULL;

  if (size) {
    data = (morai_msgs__msg__SpeedGateStatus *)allocator.zero_allocate(size, sizeof(morai_msgs__msg__SpeedGateStatus), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = morai_msgs__msg__SpeedGateStatus__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        morai_msgs__msg__SpeedGateStatus__fini(&data[i - 1]);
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
morai_msgs__msg__SpeedGateStatus__Sequence__fini(morai_msgs__msg__SpeedGateStatus__Sequence * array)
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
      morai_msgs__msg__SpeedGateStatus__fini(&array->data[i]);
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

morai_msgs__msg__SpeedGateStatus__Sequence *
morai_msgs__msg__SpeedGateStatus__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  morai_msgs__msg__SpeedGateStatus__Sequence * array = (morai_msgs__msg__SpeedGateStatus__Sequence *)allocator.allocate(sizeof(morai_msgs__msg__SpeedGateStatus__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = morai_msgs__msg__SpeedGateStatus__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
morai_msgs__msg__SpeedGateStatus__Sequence__destroy(morai_msgs__msg__SpeedGateStatus__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    morai_msgs__msg__SpeedGateStatus__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
morai_msgs__msg__SpeedGateStatus__Sequence__are_equal(const morai_msgs__msg__SpeedGateStatus__Sequence * lhs, const morai_msgs__msg__SpeedGateStatus__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!morai_msgs__msg__SpeedGateStatus__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
morai_msgs__msg__SpeedGateStatus__Sequence__copy(
  const morai_msgs__msg__SpeedGateStatus__Sequence * input,
  morai_msgs__msg__SpeedGateStatus__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(morai_msgs__msg__SpeedGateStatus);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    morai_msgs__msg__SpeedGateStatus * data =
      (morai_msgs__msg__SpeedGateStatus *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!morai_msgs__msg__SpeedGateStatus__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          morai_msgs__msg__SpeedGateStatus__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!morai_msgs__msg__SpeedGateStatus__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
