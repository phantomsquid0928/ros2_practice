// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from morai_msgs:msg/AutoDoorStatus.idl
// generated code does not contain a copyright notice

#ifndef MORAI_MSGS__MSG__DETAIL__AUTO_DOOR_STATUS__BUILDER_HPP_
#define MORAI_MSGS__MSG__DETAIL__AUTO_DOOR_STATUS__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "morai_msgs/msg/detail/auto_door_status__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace morai_msgs
{

namespace msg
{

namespace builder
{

class Init_AutoDoorStatus_status
{
public:
  explicit Init_AutoDoorStatus_status(::morai_msgs::msg::AutoDoorStatus & msg)
  : msg_(msg)
  {}
  ::morai_msgs::msg::AutoDoorStatus status(::morai_msgs::msg::AutoDoorStatus::_status_type arg)
  {
    msg_.status = std::move(arg);
    return std::move(msg_);
  }

private:
  ::morai_msgs::msg::AutoDoorStatus msg_;
};

class Init_AutoDoorStatus_id
{
public:
  explicit Init_AutoDoorStatus_id(::morai_msgs::msg::AutoDoorStatus & msg)
  : msg_(msg)
  {}
  Init_AutoDoorStatus_status id(::morai_msgs::msg::AutoDoorStatus::_id_type arg)
  {
    msg_.id = std::move(arg);
    return Init_AutoDoorStatus_status(msg_);
  }

private:
  ::morai_msgs::msg::AutoDoorStatus msg_;
};

class Init_AutoDoorStatus_header
{
public:
  Init_AutoDoorStatus_header()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_AutoDoorStatus_id header(::morai_msgs::msg::AutoDoorStatus::_header_type arg)
  {
    msg_.header = std::move(arg);
    return Init_AutoDoorStatus_id(msg_);
  }

private:
  ::morai_msgs::msg::AutoDoorStatus msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::morai_msgs::msg::AutoDoorStatus>()
{
  return morai_msgs::msg::builder::Init_AutoDoorStatus_header();
}

}  // namespace morai_msgs

#endif  // MORAI_MSGS__MSG__DETAIL__AUTO_DOOR_STATUS__BUILDER_HPP_
