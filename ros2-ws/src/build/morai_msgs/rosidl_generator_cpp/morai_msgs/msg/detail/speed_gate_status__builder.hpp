// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from morai_msgs:msg/SpeedGateStatus.idl
// generated code does not contain a copyright notice

#ifndef MORAI_MSGS__MSG__DETAIL__SPEED_GATE_STATUS__BUILDER_HPP_
#define MORAI_MSGS__MSG__DETAIL__SPEED_GATE_STATUS__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "morai_msgs/msg/detail/speed_gate_status__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace morai_msgs
{

namespace msg
{

namespace builder
{

class Init_SpeedGateStatus_status
{
public:
  explicit Init_SpeedGateStatus_status(::morai_msgs::msg::SpeedGateStatus & msg)
  : msg_(msg)
  {}
  ::morai_msgs::msg::SpeedGateStatus status(::morai_msgs::msg::SpeedGateStatus::_status_type arg)
  {
    msg_.status = std::move(arg);
    return std::move(msg_);
  }

private:
  ::morai_msgs::msg::SpeedGateStatus msg_;
};

class Init_SpeedGateStatus_id
{
public:
  explicit Init_SpeedGateStatus_id(::morai_msgs::msg::SpeedGateStatus & msg)
  : msg_(msg)
  {}
  Init_SpeedGateStatus_status id(::morai_msgs::msg::SpeedGateStatus::_id_type arg)
  {
    msg_.id = std::move(arg);
    return Init_SpeedGateStatus_status(msg_);
  }

private:
  ::morai_msgs::msg::SpeedGateStatus msg_;
};

class Init_SpeedGateStatus_header
{
public:
  Init_SpeedGateStatus_header()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_SpeedGateStatus_id header(::morai_msgs::msg::SpeedGateStatus::_header_type arg)
  {
    msg_.header = std::move(arg);
    return Init_SpeedGateStatus_id(msg_);
  }

private:
  ::morai_msgs::msg::SpeedGateStatus msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::morai_msgs::msg::SpeedGateStatus>()
{
  return morai_msgs::msg::builder::Init_SpeedGateStatus_header();
}

}  // namespace morai_msgs

#endif  // MORAI_MSGS__MSG__DETAIL__SPEED_GATE_STATUS__BUILDER_HPP_
