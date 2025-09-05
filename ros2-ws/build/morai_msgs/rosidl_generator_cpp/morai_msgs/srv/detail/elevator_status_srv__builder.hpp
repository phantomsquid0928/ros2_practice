// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from morai_msgs:srv/ElevatorStatusSrv.idl
// generated code does not contain a copyright notice

#ifndef MORAI_MSGS__SRV__DETAIL__ELEVATOR_STATUS_SRV__BUILDER_HPP_
#define MORAI_MSGS__SRV__DETAIL__ELEVATOR_STATUS_SRV__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "morai_msgs/srv/detail/elevator_status_srv__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace morai_msgs
{

namespace srv
{

namespace builder
{

class Init_ElevatorStatusSrv_Request_empty
{
public:
  Init_ElevatorStatusSrv_Request_empty()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  ::morai_msgs::srv::ElevatorStatusSrv_Request empty(::morai_msgs::srv::ElevatorStatusSrv_Request::_empty_type arg)
  {
    msg_.empty = std::move(arg);
    return std::move(msg_);
  }

private:
  ::morai_msgs::srv::ElevatorStatusSrv_Request msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::morai_msgs::srv::ElevatorStatusSrv_Request>()
{
  return morai_msgs::srv::builder::Init_ElevatorStatusSrv_Request_empty();
}

}  // namespace morai_msgs


namespace morai_msgs
{

namespace srv
{

namespace builder
{

class Init_ElevatorStatusSrv_Response_ev_velocity
{
public:
  explicit Init_ElevatorStatusSrv_Response_ev_velocity(::morai_msgs::srv::ElevatorStatusSrv_Response & msg)
  : msg_(msg)
  {}
  ::morai_msgs::srv::ElevatorStatusSrv_Response ev_velocity(::morai_msgs::srv::ElevatorStatusSrv_Response::_ev_velocity_type arg)
  {
    msg_.ev_velocity = std::move(arg);
    return std::move(msg_);
  }

private:
  ::morai_msgs::srv::ElevatorStatusSrv_Response msg_;
};

class Init_ElevatorStatusSrv_Response_ev_floor
{
public:
  explicit Init_ElevatorStatusSrv_Response_ev_floor(::morai_msgs::srv::ElevatorStatusSrv_Response & msg)
  : msg_(msg)
  {}
  Init_ElevatorStatusSrv_Response_ev_velocity ev_floor(::morai_msgs::srv::ElevatorStatusSrv_Response::_ev_floor_type arg)
  {
    msg_.ev_floor = std::move(arg);
    return Init_ElevatorStatusSrv_Response_ev_velocity(msg_);
  }

private:
  ::morai_msgs::srv::ElevatorStatusSrv_Response msg_;
};

class Init_ElevatorStatusSrv_Response_target_floor
{
public:
  explicit Init_ElevatorStatusSrv_Response_target_floor(::morai_msgs::srv::ElevatorStatusSrv_Response & msg)
  : msg_(msg)
  {}
  Init_ElevatorStatusSrv_Response_ev_floor target_floor(::morai_msgs::srv::ElevatorStatusSrv_Response::_target_floor_type arg)
  {
    msg_.target_floor = std::move(arg);
    return Init_ElevatorStatusSrv_Response_ev_floor(msg_);
  }

private:
  ::morai_msgs::srv::ElevatorStatusSrv_Response msg_;
};

class Init_ElevatorStatusSrv_Response_source_floor
{
public:
  explicit Init_ElevatorStatusSrv_Response_source_floor(::morai_msgs::srv::ElevatorStatusSrv_Response & msg)
  : msg_(msg)
  {}
  Init_ElevatorStatusSrv_Response_target_floor source_floor(::morai_msgs::srv::ElevatorStatusSrv_Response::_source_floor_type arg)
  {
    msg_.source_floor = std::move(arg);
    return Init_ElevatorStatusSrv_Response_target_floor(msg_);
  }

private:
  ::morai_msgs::srv::ElevatorStatusSrv_Response msg_;
};

class Init_ElevatorStatusSrv_Response_door_status
{
public:
  explicit Init_ElevatorStatusSrv_Response_door_status(::morai_msgs::srv::ElevatorStatusSrv_Response & msg)
  : msg_(msg)
  {}
  Init_ElevatorStatusSrv_Response_source_floor door_status(::morai_msgs::srv::ElevatorStatusSrv_Response::_door_status_type arg)
  {
    msg_.door_status = std::move(arg);
    return Init_ElevatorStatusSrv_Response_source_floor(msg_);
  }

private:
  ::morai_msgs::srv::ElevatorStatusSrv_Response msg_;
};

class Init_ElevatorStatusSrv_Response_ev_id
{
public:
  explicit Init_ElevatorStatusSrv_Response_ev_id(::morai_msgs::srv::ElevatorStatusSrv_Response & msg)
  : msg_(msg)
  {}
  Init_ElevatorStatusSrv_Response_door_status ev_id(::morai_msgs::srv::ElevatorStatusSrv_Response::_ev_id_type arg)
  {
    msg_.ev_id = std::move(arg);
    return Init_ElevatorStatusSrv_Response_door_status(msg_);
  }

private:
  ::morai_msgs::srv::ElevatorStatusSrv_Response msg_;
};

class Init_ElevatorStatusSrv_Response_time_stamp
{
public:
  explicit Init_ElevatorStatusSrv_Response_time_stamp(::morai_msgs::srv::ElevatorStatusSrv_Response & msg)
  : msg_(msg)
  {}
  Init_ElevatorStatusSrv_Response_ev_id time_stamp(::morai_msgs::srv::ElevatorStatusSrv_Response::_time_stamp_type arg)
  {
    msg_.time_stamp = std::move(arg);
    return Init_ElevatorStatusSrv_Response_ev_id(msg_);
  }

private:
  ::morai_msgs::srv::ElevatorStatusSrv_Response msg_;
};

class Init_ElevatorStatusSrv_Response_header
{
public:
  Init_ElevatorStatusSrv_Response_header()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ElevatorStatusSrv_Response_time_stamp header(::morai_msgs::srv::ElevatorStatusSrv_Response::_header_type arg)
  {
    msg_.header = std::move(arg);
    return Init_ElevatorStatusSrv_Response_time_stamp(msg_);
  }

private:
  ::morai_msgs::srv::ElevatorStatusSrv_Response msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::morai_msgs::srv::ElevatorStatusSrv_Response>()
{
  return morai_msgs::srv::builder::Init_ElevatorStatusSrv_Response_header();
}

}  // namespace morai_msgs

#endif  // MORAI_MSGS__SRV__DETAIL__ELEVATOR_STATUS_SRV__BUILDER_HPP_
