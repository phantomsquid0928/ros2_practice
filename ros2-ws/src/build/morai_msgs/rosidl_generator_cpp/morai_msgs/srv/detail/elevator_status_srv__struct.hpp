// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from morai_msgs:srv/ElevatorStatusSrv.idl
// generated code does not contain a copyright notice

#ifndef MORAI_MSGS__SRV__DETAIL__ELEVATOR_STATUS_SRV__STRUCT_HPP_
#define MORAI_MSGS__SRV__DETAIL__ELEVATOR_STATUS_SRV__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


// Include directives for member types
// Member 'empty'
#include "std_msgs/msg/detail/empty__struct.hpp"

#ifndef _WIN32
# define DEPRECATED__morai_msgs__srv__ElevatorStatusSrv_Request __attribute__((deprecated))
#else
# define DEPRECATED__morai_msgs__srv__ElevatorStatusSrv_Request __declspec(deprecated)
#endif

namespace morai_msgs
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct ElevatorStatusSrv_Request_
{
  using Type = ElevatorStatusSrv_Request_<ContainerAllocator>;

  explicit ElevatorStatusSrv_Request_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : empty(_init)
  {
    (void)_init;
  }

  explicit ElevatorStatusSrv_Request_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : empty(_alloc, _init)
  {
    (void)_init;
  }

  // field types and members
  using _empty_type =
    std_msgs::msg::Empty_<ContainerAllocator>;
  _empty_type empty;

  // setters for named parameter idiom
  Type & set__empty(
    const std_msgs::msg::Empty_<ContainerAllocator> & _arg)
  {
    this->empty = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    morai_msgs::srv::ElevatorStatusSrv_Request_<ContainerAllocator> *;
  using ConstRawPtr =
    const morai_msgs::srv::ElevatorStatusSrv_Request_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<morai_msgs::srv::ElevatorStatusSrv_Request_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<morai_msgs::srv::ElevatorStatusSrv_Request_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      morai_msgs::srv::ElevatorStatusSrv_Request_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<morai_msgs::srv::ElevatorStatusSrv_Request_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      morai_msgs::srv::ElevatorStatusSrv_Request_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<morai_msgs::srv::ElevatorStatusSrv_Request_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<morai_msgs::srv::ElevatorStatusSrv_Request_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<morai_msgs::srv::ElevatorStatusSrv_Request_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__morai_msgs__srv__ElevatorStatusSrv_Request
    std::shared_ptr<morai_msgs::srv::ElevatorStatusSrv_Request_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__morai_msgs__srv__ElevatorStatusSrv_Request
    std::shared_ptr<morai_msgs::srv::ElevatorStatusSrv_Request_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ElevatorStatusSrv_Request_ & other) const
  {
    if (this->empty != other.empty) {
      return false;
    }
    return true;
  }
  bool operator!=(const ElevatorStatusSrv_Request_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ElevatorStatusSrv_Request_

// alias to use template instance with default allocator
using ElevatorStatusSrv_Request =
  morai_msgs::srv::ElevatorStatusSrv_Request_<std::allocator<void>>;

// constant definitions

}  // namespace srv

}  // namespace morai_msgs


// Include directives for member types
// Member 'header'
#include "std_msgs/msg/detail/header__struct.hpp"

#ifndef _WIN32
# define DEPRECATED__morai_msgs__srv__ElevatorStatusSrv_Response __attribute__((deprecated))
#else
# define DEPRECATED__morai_msgs__srv__ElevatorStatusSrv_Response __declspec(deprecated)
#endif

namespace morai_msgs
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct ElevatorStatusSrv_Response_
{
  using Type = ElevatorStatusSrv_Response_<ContainerAllocator>;

  explicit ElevatorStatusSrv_Response_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : header(_init)
  {
    (void)_init;
  }

  explicit ElevatorStatusSrv_Response_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : header(_alloc, _init)
  {
    (void)_init;
  }

  // field types and members
  using _header_type =
    std_msgs::msg::Header_<ContainerAllocator>;
  _header_type header;
  using _time_stamp_type =
    std::vector<double, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<double>>;
  _time_stamp_type time_stamp;
  using _ev_id_type =
    std::vector<int64_t, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<int64_t>>;
  _ev_id_type ev_id;
  using _door_status_type =
    std::vector<int64_t, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<int64_t>>;
  _door_status_type door_status;
  using _source_floor_type =
    std::vector<int64_t, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<int64_t>>;
  _source_floor_type source_floor;
  using _target_floor_type =
    std::vector<int64_t, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<int64_t>>;
  _target_floor_type target_floor;
  using _ev_floor_type =
    std::vector<int64_t, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<int64_t>>;
  _ev_floor_type ev_floor;
  using _ev_velocity_type =
    std::vector<double, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<double>>;
  _ev_velocity_type ev_velocity;

  // setters for named parameter idiom
  Type & set__header(
    const std_msgs::msg::Header_<ContainerAllocator> & _arg)
  {
    this->header = _arg;
    return *this;
  }
  Type & set__time_stamp(
    const std::vector<double, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<double>> & _arg)
  {
    this->time_stamp = _arg;
    return *this;
  }
  Type & set__ev_id(
    const std::vector<int64_t, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<int64_t>> & _arg)
  {
    this->ev_id = _arg;
    return *this;
  }
  Type & set__door_status(
    const std::vector<int64_t, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<int64_t>> & _arg)
  {
    this->door_status = _arg;
    return *this;
  }
  Type & set__source_floor(
    const std::vector<int64_t, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<int64_t>> & _arg)
  {
    this->source_floor = _arg;
    return *this;
  }
  Type & set__target_floor(
    const std::vector<int64_t, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<int64_t>> & _arg)
  {
    this->target_floor = _arg;
    return *this;
  }
  Type & set__ev_floor(
    const std::vector<int64_t, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<int64_t>> & _arg)
  {
    this->ev_floor = _arg;
    return *this;
  }
  Type & set__ev_velocity(
    const std::vector<double, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<double>> & _arg)
  {
    this->ev_velocity = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    morai_msgs::srv::ElevatorStatusSrv_Response_<ContainerAllocator> *;
  using ConstRawPtr =
    const morai_msgs::srv::ElevatorStatusSrv_Response_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<morai_msgs::srv::ElevatorStatusSrv_Response_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<morai_msgs::srv::ElevatorStatusSrv_Response_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      morai_msgs::srv::ElevatorStatusSrv_Response_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<morai_msgs::srv::ElevatorStatusSrv_Response_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      morai_msgs::srv::ElevatorStatusSrv_Response_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<morai_msgs::srv::ElevatorStatusSrv_Response_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<morai_msgs::srv::ElevatorStatusSrv_Response_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<morai_msgs::srv::ElevatorStatusSrv_Response_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__morai_msgs__srv__ElevatorStatusSrv_Response
    std::shared_ptr<morai_msgs::srv::ElevatorStatusSrv_Response_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__morai_msgs__srv__ElevatorStatusSrv_Response
    std::shared_ptr<morai_msgs::srv::ElevatorStatusSrv_Response_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ElevatorStatusSrv_Response_ & other) const
  {
    if (this->header != other.header) {
      return false;
    }
    if (this->time_stamp != other.time_stamp) {
      return false;
    }
    if (this->ev_id != other.ev_id) {
      return false;
    }
    if (this->door_status != other.door_status) {
      return false;
    }
    if (this->source_floor != other.source_floor) {
      return false;
    }
    if (this->target_floor != other.target_floor) {
      return false;
    }
    if (this->ev_floor != other.ev_floor) {
      return false;
    }
    if (this->ev_velocity != other.ev_velocity) {
      return false;
    }
    return true;
  }
  bool operator!=(const ElevatorStatusSrv_Response_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ElevatorStatusSrv_Response_

// alias to use template instance with default allocator
using ElevatorStatusSrv_Response =
  morai_msgs::srv::ElevatorStatusSrv_Response_<std::allocator<void>>;

// constant definitions

}  // namespace srv

}  // namespace morai_msgs

namespace morai_msgs
{

namespace srv
{

struct ElevatorStatusSrv
{
  using Request = morai_msgs::srv::ElevatorStatusSrv_Request;
  using Response = morai_msgs::srv::ElevatorStatusSrv_Response;
};

}  // namespace srv

}  // namespace morai_msgs

#endif  // MORAI_MSGS__SRV__DETAIL__ELEVATOR_STATUS_SRV__STRUCT_HPP_
