workspace "valid architecture" "valid architecture scenario 1" {

  model {
    Software_Developer = person "Person" "A person who uses the system" "Person"
    softwaresystem__1 = softwareSystem "Software System" {
      description "A software system"
      tags "Software System"
      softwaresystem__1__container = container "Frontend" {
        tags "WebApp" "UI Layer" "Web Browser"
      }
      softwaresystem__1__container__1 = container "Backend" {
        tags "Application" "Service Layer"
      }
      softwaresystem__1__container__2 = container "Database" {
        tags "Database" "persistance layer"
      }
      softwaresystem__1__container__3 = container "API" {
        tags "API Layer" "Api"
      }
      softwaresystem__1__container -> softwaresystem__1__container__3 "Calls" "HTTPS"
      softwaresystem__1__container__3 -> softwaresystem__1__container__1 "Uses"
      softwaresystem__1__container__1 -> softwaresystem__1__container__2 "Uses"
    }
    Software_Developer -> softwaresystem__1 "Uses"
  }

  views {
    systemLandscape "system-landscape-4045-d" {
      include *
      autoLayout tb
      title "System Landscape"
    }
    container softwaresystem__1 "container-softwaresystem-1-6026-d" {
      include *
      autoLayout tb
      title "Container View: Software System"
    }
  }

}
