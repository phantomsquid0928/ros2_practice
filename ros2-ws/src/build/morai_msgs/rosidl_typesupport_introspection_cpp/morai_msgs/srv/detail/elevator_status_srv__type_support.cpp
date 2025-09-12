// generated from rosidl_typesupport_introspection_cpp/resource/idl__type_support.cpp.em
// with input from morai_msgs:srv/ElevatorStatusSrv.idl
// generated code does not contain a copyright notice

#include "array"
#include "cstddef"
#include "string"
#include "vector"
#include "rosidl_runtime_c/message_type_support_struct.h"
#include "rosidl_typesupport_cpp/message_type_support.hpp"
#include "rosidl_typesupport_interface/macros.h"
#include "morai_msgs/srv/detail/elevator_status_srv__struct.hpp"
#include "rosidl_typesupport_introspection_cpp/field_types.hpp"
#include "rosidl_typesupport_introspection_cpp/identifier.hpp"
#include "rosidl_typesupport_introspection_cpp/message_introspection.hpp"
#include "rosidl_typesupport_introspection_cpp/message_type_support_decl.hpp"
#include "rosidl_typesupport_introspection_cpp/visibility_control.h"

namespace morai_msgs
{

namespace srv
{

namespace rosidl_typesupport_introspection_cpp
{

void ElevatorStatusSrv_Request_init_function(
  void * message_memory, rosidl_runtime_cpp::MessageInitialization _init)
{
  new (message_memory) morai_msgs::srv::ElevatorStatusSrv_Request(_init);
}

void ElevatorStatusSrv_Request_fini_function(void * message_memory)
{
  auto typed_message = static_cast<morai_msgs::srv::ElevatorStatusSrv_Request *>(message_memory);
  typed_message->~ElevatorStatusSrv_Request();
}

static const ::rosidl_typesupport_introspection_cpp::MessageMember ElevatorStatusSrv_Request_message_member_array[1] = {
  {
    "empty",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_MESSAGE,  // type
    0,  // upper bound of string
    ::rosidl_typesupport_introspection_cpp::get_message_type_support_handle<std_msgs::msg::Empty>(),  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(morai_msgs::srv::ElevatorStatusSrv_Request, empty),  // bytes offset in struct
    nullptr,  // default value
    nullptr,  // size() function pointer
    nullptr,  // get_const(index) function pointer
    nullptr,  // get(index) function pointer
    nullptr,  // fetch(index, &value) function pointer
    nullptr,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  }
};

static const ::rosidl_typesupport_introspection_cpp::MessageMembers ElevatorStatusSrv_Request_message_members = {
  "morai_msgs::srv",  // message namespace
  "ElevatorStatusSrv_Request",  // message name
  1,  // number of fields
  sizeof(morai_msgs::srv::ElevatorStatusSrv_Request),
  ElevatorStatusSrv_Request_message_member_array,  // message members
  ElevatorStatusSrv_Request_init_function,  // function to initialize message memory (memory has to be allocated)
  ElevatorStatusSrv_Request_fini_function  // function to terminate message instance (will not free memory)
};

static const rosidl_message_type_support_t ElevatorStatusSrv_Request_message_type_support_handle = {
  ::rosidl_typesupport_introspection_cpp::typesupport_identifier,
  &ElevatorStatusSrv_Request_message_members,
  get_message_typesupport_handle_function,
};

}  // namespace rosidl_typesupport_introspection_cpp

}  // namespace srv

}  // namespace morai_msgs


namespace rosidl_typesupport_introspection_cpp
{

template<>
ROSIDL_TYPESUPPORT_INTROSPECTION_CPP_PUBLIC
const rosidl_message_type_support_t *
get_message_type_support_handle<morai_msgs::srv::ElevatorStatusSrv_Request>()
{
  return &::morai_msgs::srv::rosidl_typesupport_introspection_cpp::ElevatorStatusSrv_Request_message_type_support_handle;
}

}  // namespace rosidl_typesupport_introspection_cpp

#ifdef __cplusplus
extern "C"
{
#endif

ROSIDL_TYPESUPPORT_INTROSPECTION_CPP_PUBLIC
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_cpp, morai_msgs, srv, ElevatorStatusSrv_Request)() {
  return &::morai_msgs::srv::rosidl_typesupport_introspection_cpp::ElevatorStatusSrv_Request_message_type_support_handle;
}

#ifdef __cplusplus
}
#endif

// already included above
// #include "array"
// already included above
// #include "cstddef"
// already included above
// #include "string"
// already included above
// #include "vector"
// already included above
// #include "rosidl_runtime_c/message_type_support_struct.h"
// already included above
// #include "rosidl_typesupport_cpp/message_type_support.hpp"
// already included above
// #include "rosidl_typesupport_interface/macros.h"
// already included above
// #include "morai_msgs/srv/detail/elevator_status_srv__struct.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/field_types.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/identifier.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/message_introspection.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/message_type_support_decl.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/visibility_control.h"

namespace morai_msgs
{

namespace srv
{

namespace rosidl_typesupport_introspection_cpp
{

void ElevatorStatusSrv_Response_init_function(
  void * message_memory, rosidl_runtime_cpp::MessageInitialization _init)
{
  new (message_memory) morai_msgs::srv::ElevatorStatusSrv_Response(_init);
}

void ElevatorStatusSrv_Response_fini_function(void * message_memory)
{
  auto typed_message = static_cast<morai_msgs::srv::ElevatorStatusSrv_Response *>(message_memory);
  typed_message->~ElevatorStatusSrv_Response();
}

size_t size_function__ElevatorStatusSrv_Response__time_stamp(const void * untyped_member)
{
  const auto * member = reinterpret_cast<const std::vector<double> *>(untyped_member);
  return member->size();
}

const void * get_const_function__ElevatorStatusSrv_Response__time_stamp(const void * untyped_member, size_t index)
{
  const auto & member =
    *reinterpret_cast<const std::vector<double> *>(untyped_member);
  return &member[index];
}

void * get_function__ElevatorStatusSrv_Response__time_stamp(void * untyped_member, size_t index)
{
  auto & member =
    *reinterpret_cast<std::vector<double> *>(untyped_member);
  return &member[index];
}

void fetch_function__ElevatorStatusSrv_Response__time_stamp(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const auto & item = *reinterpret_cast<const double *>(
    get_const_function__ElevatorStatusSrv_Response__time_stamp(untyped_member, index));
  auto & value = *reinterpret_cast<double *>(untyped_value);
  value = item;
}

void assign_function__ElevatorStatusSrv_Response__time_stamp(
  void * untyped_member, size_t index, const void * untyped_value)
{
  auto & item = *reinterpret_cast<double *>(
    get_function__ElevatorStatusSrv_Response__time_stamp(untyped_member, index));
  const auto & value = *reinterpret_cast<const double *>(untyped_value);
  item = value;
}

void resize_function__ElevatorStatusSrv_Response__time_stamp(void * untyped_member, size_t size)
{
  auto * member =
    reinterpret_cast<std::vector<double> *>(untyped_member);
  member->resize(size);
}

size_t size_function__ElevatorStatusSrv_Response__ev_id(const void * untyped_member)
{
  const auto * member = reinterpret_cast<const std::vector<int64_t> *>(untyped_member);
  return member->size();
}

const void * get_const_function__ElevatorStatusSrv_Response__ev_id(const void * untyped_member, size_t index)
{
  const auto & member =
    *reinterpret_cast<const std::vector<int64_t> *>(untyped_member);
  return &member[index];
}

void * get_function__ElevatorStatusSrv_Response__ev_id(void * untyped_member, size_t index)
{
  auto & member =
    *reinterpret_cast<std::vector<int64_t> *>(untyped_member);
  return &member[index];
}

void fetch_function__ElevatorStatusSrv_Response__ev_id(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const auto & item = *reinterpret_cast<const int64_t *>(
    get_const_function__ElevatorStatusSrv_Response__ev_id(untyped_member, index));
  auto & value = *reinterpret_cast<int64_t *>(untyped_value);
  value = item;
}

void assign_function__ElevatorStatusSrv_Response__ev_id(
  void * untyped_member, size_t index, const void * untyped_value)
{
  auto & item = *reinterpret_cast<int64_t *>(
    get_function__ElevatorStatusSrv_Response__ev_id(untyped_member, index));
  const auto & value = *reinterpret_cast<const int64_t *>(untyped_value);
  item = value;
}

void resize_function__ElevatorStatusSrv_Response__ev_id(void * untyped_member, size_t size)
{
  auto * member =
    reinterpret_cast<std::vector<int64_t> *>(untyped_member);
  member->resize(size);
}

size_t size_function__ElevatorStatusSrv_Response__door_status(const void * untyped_member)
{
  const auto * member = reinterpret_cast<const std::vector<int64_t> *>(untyped_member);
  return member->size();
}

const void * get_const_function__ElevatorStatusSrv_Response__door_status(const void * untyped_member, size_t index)
{
  const auto & member =
    *reinterpret_cast<const std::vector<int64_t> *>(untyped_member);
  return &member[index];
}

void * get_function__ElevatorStatusSrv_Response__door_status(void * untyped_member, size_t index)
{
  auto & member =
    *reinterpret_cast<std::vector<int64_t> *>(untyped_member);
  return &member[index];
}

void fetch_function__ElevatorStatusSrv_Response__door_status(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const auto & item = *reinterpret_cast<const int64_t *>(
    get_const_function__ElevatorStatusSrv_Response__door_status(untyped_member, index));
  auto & value = *reinterpret_cast<int64_t *>(untyped_value);
  value = item;
}

void assign_function__ElevatorStatusSrv_Response__door_status(
  void * untyped_member, size_t index, const void * untyped_value)
{
  auto & item = *reinterpret_cast<int64_t *>(
    get_function__ElevatorStatusSrv_Response__door_status(untyped_member, index));
  const auto & value = *reinterpret_cast<const int64_t *>(untyped_value);
  item = value;
}

void resize_function__ElevatorStatusSrv_Response__door_status(void * untyped_member, size_t size)
{
  auto * member =
    reinterpret_cast<std::vector<int64_t> *>(untyped_member);
  member->resize(size);
}

size_t size_function__ElevatorStatusSrv_Response__source_floor(const void * untyped_member)
{
  const auto * member = reinterpret_cast<const std::vector<int64_t> *>(untyped_member);
  return member->size();
}

const void * get_const_function__ElevatorStatusSrv_Response__source_floor(const void * untyped_member, size_t index)
{
  const auto & member =
    *reinterpret_cast<const std::vector<int64_t> *>(untyped_member);
  return &member[index];
}

void * get_function__ElevatorStatusSrv_Response__source_floor(void * untyped_member, size_t index)
{
  auto & member =
    *reinterpret_cast<std::vector<int64_t> *>(untyped_member);
  return &member[index];
}

void fetch_function__ElevatorStatusSrv_Response__source_floor(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const auto & item = *reinterpret_cast<const int64_t *>(
    get_const_function__ElevatorStatusSrv_Response__source_floor(untyped_member, index));
  auto & value = *reinterpret_cast<int64_t *>(untyped_value);
  value = item;
}

void assign_function__ElevatorStatusSrv_Response__source_floor(
  void * untyped_member, size_t index, const void * untyped_value)
{
  auto & item = *reinterpret_cast<int64_t *>(
    get_function__ElevatorStatusSrv_Response__source_floor(untyped_member, index));
  const auto & value = *reinterpret_cast<const int64_t *>(untyped_value);
  item = value;
}

void resize_function__ElevatorStatusSrv_Response__source_floor(void * untyped_member, size_t size)
{
  auto * member =
    reinterpret_cast<std::vector<int64_t> *>(untyped_member);
  member->resize(size);
}

size_t size_function__ElevatorStatusSrv_Response__target_floor(const void * untyped_member)
{
  const auto * member = reinterpret_cast<const std::vector<int64_t> *>(untyped_member);
  return member->size();
}

const void * get_const_function__ElevatorStatusSrv_Response__target_floor(const void * untyped_member, size_t index)
{
  const auto & member =
    *reinterpret_cast<const std::vector<int64_t> *>(untyped_member);
  return &member[index];
}

void * get_function__ElevatorStatusSrv_Response__target_floor(void * untyped_member, size_t index)
{
  auto & member =
    *reinterpret_cast<std::vector<int64_t> *>(untyped_member);
  return &member[index];
}

void fetch_function__ElevatorStatusSrv_Response__target_floor(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const auto & item = *reinterpret_cast<const int64_t *>(
    get_const_function__ElevatorStatusSrv_Response__target_floor(untyped_member, index));
  auto & value = *reinterpret_cast<int64_t *>(untyped_value);
  value = item;
}

void assign_function__ElevatorStatusSrv_Response__target_floor(
  void * untyped_member, size_t index, const void * untyped_value)
{
  auto & item = *reinterpret_cast<int64_t *>(
    get_function__ElevatorStatusSrv_Response__target_floor(untyped_member, index));
  const auto & value = *reinterpret_cast<const int64_t *>(untyped_value);
  item = value;
}

void resize_function__ElevatorStatusSrv_Response__target_floor(void * untyped_member, size_t size)
{
  auto * member =
    reinterpret_cast<std::vector<int64_t> *>(untyped_member);
  member->resize(size);
}

size_t size_function__ElevatorStatusSrv_Response__ev_floor(const void * untyped_member)
{
  const auto * member = reinterpret_cast<const std::vector<int64_t> *>(untyped_member);
  return member->size();
}

const void * get_const_function__ElevatorStatusSrv_Response__ev_floor(const void * untyped_member, size_t index)
{
  const auto & member =
    *reinterpret_cast<const std::vector<int64_t> *>(untyped_member);
  return &member[index];
}

void * get_function__ElevatorStatusSrv_Response__ev_floor(void * untyped_member, size_t index)
{
  auto & member =
    *reinterpret_cast<std::vector<int64_t> *>(untyped_member);
  return &member[index];
}

void fetch_function__ElevatorStatusSrv_Response__ev_floor(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const auto & item = *reinterpret_cast<const int64_t *>(
    get_const_function__ElevatorStatusSrv_Response__ev_floor(untyped_member, index));
  auto & value = *reinterpret_cast<int64_t *>(untyped_value);
  value = item;
}

void assign_function__ElevatorStatusSrv_Response__ev_floor(
  void * untyped_member, size_t index, const void * untyped_value)
{
  auto & item = *reinterpret_cast<int64_t *>(
    get_function__ElevatorStatusSrv_Response__ev_floor(untyped_member, index));
  const auto & value = *reinterpret_cast<const int64_t *>(untyped_value);
  item = value;
}

void resize_function__ElevatorStatusSrv_Response__ev_floor(void * untyped_member, size_t size)
{
  auto * member =
    reinterpret_cast<std::vector<int64_t> *>(untyped_member);
  member->resize(size);
}

size_t size_function__ElevatorStatusSrv_Response__ev_velocity(const void * untyped_member)
{
  const auto * member = reinterpret_cast<const std::vector<double> *>(untyped_member);
  return member->size();
}

const void * get_const_function__ElevatorStatusSrv_Response__ev_velocity(const void * untyped_member, size_t index)
{
  const auto & member =
    *reinterpret_cast<const std::vector<double> *>(untyped_member);
  return &member[index];
}

void * get_function__ElevatorStatusSrv_Response__ev_velocity(void * untyped_member, size_t index)
{
  auto & member =
    *reinterpret_cast<std::vector<double> *>(untyped_member);
  return &member[index];
}

void fetch_function__ElevatorStatusSrv_Response__ev_velocity(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const auto & item = *reinterpret_cast<const double *>(
    get_const_function__ElevatorStatusSrv_Response__ev_velocity(untyped_member, index));
  auto & value = *reinterpret_cast<double *>(untyped_value);
  value = item;
}

void assign_function__ElevatorStatusSrv_Response__ev_velocity(
  void * untyped_member, size_t index, const void * untyped_value)
{
  auto & item = *reinterpret_cast<double *>(
    get_function__ElevatorStatusSrv_Response__ev_velocity(untyped_member, index));
  const auto & value = *reinterpret_cast<const double *>(untyped_value);
  item = value;
}

void resize_function__ElevatorStatusSrv_Response__ev_velocity(void * untyped_member, size_t size)
{
  auto * member =
    reinterpret_cast<std::vector<double> *>(untyped_member);
  member->resize(size);
}

static const ::rosidl_typesupport_introspection_cpp::MessageMember ElevatorStatusSrv_Response_message_member_array[8] = {
  {
    "header",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_MESSAGE,  // type
    0,  // upper bound of string
    ::rosidl_typesupport_introspection_cpp::get_message_type_support_handle<std_msgs::msg::Header>(),  // members of sub message
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(morai_msgs::srv::ElevatorStatusSrv_Response, header),  // bytes offset in struct
    nullptr,  // default value
    nullptr,  // size() function pointer
    nullptr,  // get_const(index) function pointer
    nullptr,  // get(index) function pointer
    nullptr,  // fetch(index, &value) function pointer
    nullptr,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  },
  {
    "time_stamp",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    true,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(morai_msgs::srv::ElevatorStatusSrv_Response, time_stamp),  // bytes offset in struct
    nullptr,  // default value
    size_function__ElevatorStatusSrv_Response__time_stamp,  // size() function pointer
    get_const_function__ElevatorStatusSrv_Response__time_stamp,  // get_const(index) function pointer
    get_function__ElevatorStatusSrv_Response__time_stamp,  // get(index) function pointer
    fetch_function__ElevatorStatusSrv_Response__time_stamp,  // fetch(index, &value) function pointer
    assign_function__ElevatorStatusSrv_Response__time_stamp,  // assign(index, value) function pointer
    resize_function__ElevatorStatusSrv_Response__time_stamp  // resize(index) function pointer
  },
  {
    "ev_id",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_INT64,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    true,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(morai_msgs::srv::ElevatorStatusSrv_Response, ev_id),  // bytes offset in struct
    nullptr,  // default value
    size_function__ElevatorStatusSrv_Response__ev_id,  // size() function pointer
    get_const_function__ElevatorStatusSrv_Response__ev_id,  // get_const(index) function pointer
    get_function__ElevatorStatusSrv_Response__ev_id,  // get(index) function pointer
    fetch_function__ElevatorStatusSrv_Response__ev_id,  // fetch(index, &value) function pointer
    assign_function__ElevatorStatusSrv_Response__ev_id,  // assign(index, value) function pointer
    resize_function__ElevatorStatusSrv_Response__ev_id  // resize(index) function pointer
  },
  {
    "door_status",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_INT64,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    true,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(morai_msgs::srv::ElevatorStatusSrv_Response, door_status),  // bytes offset in struct
    nullptr,  // default value
    size_function__ElevatorStatusSrv_Response__door_status,  // size() function pointer
    get_const_function__ElevatorStatusSrv_Response__door_status,  // get_const(index) function pointer
    get_function__ElevatorStatusSrv_Response__door_status,  // get(index) function pointer
    fetch_function__ElevatorStatusSrv_Response__door_status,  // fetch(index, &value) function pointer
    assign_function__ElevatorStatusSrv_Response__door_status,  // assign(index, value) function pointer
    resize_function__ElevatorStatusSrv_Response__door_status  // resize(index) function pointer
  },
  {
    "source_floor",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_INT64,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    true,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(morai_msgs::srv::ElevatorStatusSrv_Response, source_floor),  // bytes offset in struct
    nullptr,  // default value
    size_function__ElevatorStatusSrv_Response__source_floor,  // size() function pointer
    get_const_function__ElevatorStatusSrv_Response__source_floor,  // get_const(index) function pointer
    get_function__ElevatorStatusSrv_Response__source_floor,  // get(index) function pointer
    fetch_function__ElevatorStatusSrv_Response__source_floor,  // fetch(index, &value) function pointer
    assign_function__ElevatorStatusSrv_Response__source_floor,  // assign(index, value) function pointer
    resize_function__ElevatorStatusSrv_Response__source_floor  // resize(index) function pointer
  },
  {
    "target_floor",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_INT64,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    true,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(morai_msgs::srv::ElevatorStatusSrv_Response, target_floor),  // bytes offset in struct
    nullptr,  // default value
    size_function__ElevatorStatusSrv_Response__target_floor,  // size() function pointer
    get_const_function__ElevatorStatusSrv_Response__target_floor,  // get_const(index) function pointer
    get_function__ElevatorStatusSrv_Response__target_floor,  // get(index) function pointer
    fetch_function__ElevatorStatusSrv_Response__target_floor,  // fetch(index, &value) function pointer
    assign_function__ElevatorStatusSrv_Response__target_floor,  // assign(index, value) function pointer
    resize_function__ElevatorStatusSrv_Response__target_floor  // resize(index) function pointer
  },
  {
    "ev_floor",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_INT64,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    true,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(morai_msgs::srv::ElevatorStatusSrv_Response, ev_floor),  // bytes offset in struct
    nullptr,  // default value
    size_function__ElevatorStatusSrv_Response__ev_floor,  // size() function pointer
    get_const_function__ElevatorStatusSrv_Response__ev_floor,  // get_const(index) function pointer
    get_function__ElevatorStatusSrv_Response__ev_floor,  // get(index) function pointer
    fetch_function__ElevatorStatusSrv_Response__ev_floor,  // fetch(index, &value) function pointer
    assign_function__ElevatorStatusSrv_Response__ev_floor,  // assign(index, value) function pointer
    resize_function__ElevatorStatusSrv_Response__ev_floor  // resize(index) function pointer
  },
  {
    "ev_velocity",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    true,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(morai_msgs::srv::ElevatorStatusSrv_Response, ev_velocity),  // bytes offset in struct
    nullptr,  // default value
    size_function__ElevatorStatusSrv_Response__ev_velocity,  // size() function pointer
    get_const_function__ElevatorStatusSrv_Response__ev_velocity,  // get_const(index) function pointer
    get_function__ElevatorStatusSrv_Response__ev_velocity,  // get(index) function pointer
    fetch_function__ElevatorStatusSrv_Response__ev_velocity,  // fetch(index, &value) function pointer
    assign_function__ElevatorStatusSrv_Response__ev_velocity,  // assign(index, value) function pointer
    resize_function__ElevatorStatusSrv_Response__ev_velocity  // resize(index) function pointer
  }
};

static const ::rosidl_typesupport_introspection_cpp::MessageMembers ElevatorStatusSrv_Response_message_members = {
  "morai_msgs::srv",  // message namespace
  "ElevatorStatusSrv_Response",  // message name
  8,  // number of fields
  sizeof(morai_msgs::srv::ElevatorStatusSrv_Response),
  ElevatorStatusSrv_Response_message_member_array,  // message members
  ElevatorStatusSrv_Response_init_function,  // function to initialize message memory (memory has to be allocated)
  ElevatorStatusSrv_Response_fini_function  // function to terminate message instance (will not free memory)
};

static const rosidl_message_type_support_t ElevatorStatusSrv_Response_message_type_support_handle = {
  ::rosidl_typesupport_introspection_cpp::typesupport_identifier,
  &ElevatorStatusSrv_Response_message_members,
  get_message_typesupport_handle_function,
};

}  // namespace rosidl_typesupport_introspection_cpp

}  // namespace srv

}  // namespace morai_msgs


namespace rosidl_typesupport_introspection_cpp
{

template<>
ROSIDL_TYPESUPPORT_INTROSPECTION_CPP_PUBLIC
const rosidl_message_type_support_t *
get_message_type_support_handle<morai_msgs::srv::ElevatorStatusSrv_Response>()
{
  return &::morai_msgs::srv::rosidl_typesupport_introspection_cpp::ElevatorStatusSrv_Response_message_type_support_handle;
}

}  // namespace rosidl_typesupport_introspection_cpp

#ifdef __cplusplus
extern "C"
{
#endif

ROSIDL_TYPESUPPORT_INTROSPECTION_CPP_PUBLIC
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_cpp, morai_msgs, srv, ElevatorStatusSrv_Response)() {
  return &::morai_msgs::srv::rosidl_typesupport_introspection_cpp::ElevatorStatusSrv_Response_message_type_support_handle;
}

#ifdef __cplusplus
}
#endif

#include "rosidl_runtime_c/service_type_support_struct.h"
// already included above
// #include "rosidl_typesupport_cpp/message_type_support.hpp"
#include "rosidl_typesupport_cpp/service_type_support.hpp"
// already included above
// #include "rosidl_typesupport_interface/macros.h"
// already included above
// #include "rosidl_typesupport_introspection_cpp/visibility_control.h"
// already included above
// #include "morai_msgs/srv/detail/elevator_status_srv__struct.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/identifier.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/message_type_support_decl.hpp"
#include "rosidl_typesupport_introspection_cpp/service_introspection.hpp"
#include "rosidl_typesupport_introspection_cpp/service_type_support_decl.hpp"

namespace morai_msgs
{

namespace srv
{

namespace rosidl_typesupport_introspection_cpp
{

// this is intentionally not const to allow initialization later to prevent an initialization race
static ::rosidl_typesupport_introspection_cpp::ServiceMembers ElevatorStatusSrv_service_members = {
  "morai_msgs::srv",  // service namespace
  "ElevatorStatusSrv",  // service name
  // these two fields are initialized below on the first access
  // see get_service_type_support_handle<morai_msgs::srv::ElevatorStatusSrv>()
  nullptr,  // request message
  nullptr  // response message
};

static const rosidl_service_type_support_t ElevatorStatusSrv_service_type_support_handle = {
  ::rosidl_typesupport_introspection_cpp::typesupport_identifier,
  &ElevatorStatusSrv_service_members,
  get_service_typesupport_handle_function,
};

}  // namespace rosidl_typesupport_introspection_cpp

}  // namespace srv

}  // namespace morai_msgs


namespace rosidl_typesupport_introspection_cpp
{

template<>
ROSIDL_TYPESUPPORT_INTROSPECTION_CPP_PUBLIC
const rosidl_service_type_support_t *
get_service_type_support_handle<morai_msgs::srv::ElevatorStatusSrv>()
{
  // get a handle to the value to be returned
  auto service_type_support =
    &::morai_msgs::srv::rosidl_typesupport_introspection_cpp::ElevatorStatusSrv_service_type_support_handle;
  // get a non-const and properly typed version of the data void *
  auto service_members = const_cast<::rosidl_typesupport_introspection_cpp::ServiceMembers *>(
    static_cast<const ::rosidl_typesupport_introspection_cpp::ServiceMembers *>(
      service_type_support->data));
  // make sure that both the request_members_ and the response_members_ are initialized
  // if they are not, initialize them
  if (
    service_members->request_members_ == nullptr ||
    service_members->response_members_ == nullptr)
  {
    // initialize the request_members_ with the static function from the external library
    service_members->request_members_ = static_cast<
      const ::rosidl_typesupport_introspection_cpp::MessageMembers *
      >(
      ::rosidl_typesupport_introspection_cpp::get_message_type_support_handle<
        ::morai_msgs::srv::ElevatorStatusSrv_Request
      >()->data
      );
    // initialize the response_members_ with the static function from the external library
    service_members->response_members_ = static_cast<
      const ::rosidl_typesupport_introspection_cpp::MessageMembers *
      >(
      ::rosidl_typesupport_introspection_cpp::get_message_type_support_handle<
        ::morai_msgs::srv::ElevatorStatusSrv_Response
      >()->data
      );
  }
  // finally return the properly initialized service_type_support handle
  return service_type_support;
}

}  // namespace rosidl_typesupport_introspection_cpp

#ifdef __cplusplus
extern "C"
{
#endif

ROSIDL_TYPESUPPORT_INTROSPECTION_CPP_PUBLIC
const rosidl_service_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__SERVICE_SYMBOL_NAME(rosidl_typesupport_introspection_cpp, morai_msgs, srv, ElevatorStatusSrv)() {
  return ::rosidl_typesupport_introspection_cpp::get_service_type_support_handle<morai_msgs::srv::ElevatorStatusSrv>();
}

#ifdef __cplusplus
}
#endif
