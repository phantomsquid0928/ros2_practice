// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from morai_msgs:msg/ElevatorCtrlCmd.idl
// generated code does not contain a copyright notice

#ifndef MORAI_MSGS__MSG__DETAIL__ELEVATOR_CTRL_CMD__STRUCT_HPP_
#define MORAI_MSGS__MSG__DETAIL__ELEVATOR_CTRL_CMD__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


// Include directives for member types
// Member 'header'
#include "std_msgs/msg/detail/header__struct.hpp"

#ifndef _WIN32
# define DEPRECATED__morai_msgs__msg__ElevatorCtrlCmd __attribute__((deprecated))
#else
# define DEPRECATED__morai_msgs__msg__ElevatorCtrlCmd __declspec(deprecated)
#endif

namespace morai_msgs
{

namespace msg
{

// message struct
template<class ContainerAllocator>
struct ElevatorCtrlCmd_
{
  using Type = ElevatorCtrlCmd_<ContainerAllocator>;

  explicit ElevatorCtrlCmd_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : header(_init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->ev_id = 0ll;
      this->door_open_signal = false;
      this->door_close_signal = false;
      this->source_floor_control_signal = false;
      this->target_floor_control_signal = false;
      this->source_floor = 0ll;
      this->target_floor = 0ll;
      this->departure_acceleration = 0.0;
      this->arrival_acceleration = 0.0;
      this->target_velocity = 0.0;
    }
  }

  explicit ElevatorCtrlCmd_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : header(_alloc, _init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->ev_id = 0ll;
      this->door_open_signal = false;
      this->door_close_signal = false;
      this->source_floor_control_signal = false;
      this->target_floor_control_signal = false;
      this->source_floor = 0ll;
      this->target_floor = 0ll;
      this->departure_acceleration = 0.0;
      this->arrival_acceleration = 0.0;
      this->target_velocity = 0.0;
    }
  }

  // field types and members
  using _header_type =
    std_msgs::msg::Header_<ContainerAllocator>;
  _header_type header;
  using _ev_id_type =
    int64_t;
  _ev_id_type ev_id;
  using _door_open_signal_type =
    bool;
  _door_open_signal_type door_open_signal;
  using _door_close_signal_type =
    bool;
  _door_close_signal_type door_close_signal;
  using _source_floor_control_signal_type =
    bool;
  _source_floor_control_signal_type source_floor_control_signal;
  using _target_floor_control_signal_type =
    bool;
  _target_floor_control_signal_type target_floor_control_signal;
  using _source_floor_type =
    int64_t;
  _source_floor_type source_floor;
  using _target_floor_type =
    int64_t;
  _target_floor_type target_floor;
  using _departure_acceleration_type =
    double;
  _departure_acceleration_type departure_acceleration;
  using _arrival_acceleration_type =
    double;
  _arrival_acceleration_type arrival_acceleration;
  using _target_velocity_type =
    double;
  _target_velocity_type target_velocity;

  // setters for named parameter idiom
  Type & set__header(
    const std_msgs::msg::Header_<ContainerAllocator> & _arg)
  {
    this->header = _arg;
    return *this;
  }
  Type & set__ev_id(
    const int64_t & _arg)
  {
    this->ev_id = _arg;
    return *this;
  }
  Type & set__door_open_signal(
    const bool & _arg)
  {
    this->door_open_signal = _arg;
    return *this;
  }
  Type & set__door_close_signal(
    const bool & _arg)
  {
    this->door_close_signal = _arg;
    return *this;
  }
  Type & set__source_floor_control_signal(
    const bool & _arg)
  {
    this->source_floor_control_signal = _arg;
    return *this;
  }
  Type & set__target_floor_control_signal(
    const bool & _arg)
  {
    this->target_floor_control_signal = _arg;
    return *this;
  }
  Type & set__source_floor(
    const int64_t & _arg)
  {
    this->source_floor = _arg;
    return *this;
  }
  Type & set__target_floor(
    const int64_t & _arg)
  {
    this->target_floor = _arg;
    return *this;
  }
  Type & set__departure_acceleration(
    const double & _arg)
  {
    this->departure_acceleration = _arg;
    return *this;
  }
  Type & set__arrival_acceleration(
    const double & _arg)
  {
    this->arrival_acceleration = _arg;
    return *this;
  }
  Type & set__target_velocity(
    const double & _arg)
  {
    this->target_velocity = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    morai_msgs::msg::ElevatorCtrlCmd_<ContainerAllocator> *;
  using ConstRawPtr =
    const morai_msgs::msg::ElevatorCtrlCmd_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<morai_msgs::msg::ElevatorCtrlCmd_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<morai_msgs::msg::ElevatorCtrlCmd_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      morai_msgs::msg::ElevatorCtrlCmd_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<morai_msgs::msg::ElevatorCtrlCmd_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      morai_msgs::msg::ElevatorCtrlCmd_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<morai_msgs::msg::ElevatorCtrlCmd_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<morai_msgs::msg::ElevatorCtrlCmd_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<morai_msgs::msg::ElevatorCtrlCmd_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__morai_msgs__msg__ElevatorCtrlCmd
    std::shared_ptr<morai_msgs::msg::ElevatorCtrlCmd_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__morai_msgs__msg__ElevatorCtrlCmd
    std::shared_ptr<morai_msgs::msg::ElevatorCtrlCmd_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ElevatorCtrlCmd_ & other) const
  {
    if (this->header != other.header) {
      return false;
    }
    if (this->ev_id != other.ev_id) {
      return false;
    }
    if (this->door_open_signal != other.door_open_signal) {
      return false;
    }
    if (this->door_close_signal != other.door_close_signal) {
      return false;
    }
    if (this->source_floor_control_signal != other.source_floor_control_signal) {
      return false;
    }
    if (this->target_floor_control_signal != other.target_floor_control_signal) {
      return false;
    }
    if (this->source_floor != other.source_floor) {
      return false;
    }
    if (this->target_floor != other.target_floor) {
      return false;
    }
    if (this->departure_acceleration != other.departure_acceleration) {
      return false;
    }
    if (this->arrival_acceleration != other.arrival_acceleration) {
      return false;
    }
    if (this->target_velocity != other.target_velocity) {
      return false;
    }
    return true;
  }
  bool operator!=(const ElevatorCtrlCmd_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ElevatorCtrlCmd_

// alias to use template instance with default allocator
using ElevatorCtrlCmd =
  morai_msgs::msg::ElevatorCtrlCmd_<std::allocator<void>>;

// constant definitions

}  // namespace msg

}  // namespace morai_msgs

#endif  // MORAI_MSGS__MSG__DETAIL__ELEVATOR_CTRL_CMD__STRUCT_HPP_
