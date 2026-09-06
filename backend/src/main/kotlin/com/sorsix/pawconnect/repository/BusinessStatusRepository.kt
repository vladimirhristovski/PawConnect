package com.sorsix.pawconnect.repository

import com.sorsix.pawconnect.domain.BusinessStatus
import org.springframework.data.jpa.repository.JpaRepository

interface BusinessStatusRepository : JpaRepository<BusinessStatus, Long> {
    fun findByCode(code: String): BusinessStatus?
}
