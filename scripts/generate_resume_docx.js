#!/usr/bin/env node
/**
 * 简历 DOCX 生成器
 * 将结构化的简历文本转换为规范的 Word 文档
 */

const fs = require('fs');
const path = require('path');
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, 
        AlignmentType, HeadingLevel, LevelFormat, BorderStyle } = require('docx');

// 数据落盘目录：基于本脚本位置推算（跨平台可用）；可用 JOB_HUNTING_HOME 环境变量覆盖
const MEMORY_DIR = process.env.JOB_HUNTING_HOME
  ? path.join(process.env.JOB_HUNTING_HOME, 'memory', 'job-hunting')
  : path.join(__dirname, '..', 'memory', 'job-hunting');

// 读取简历文本
const resumeText = fs.readFileSync(process.argv[2] || path.join(MEMORY_DIR, 'resumes', 'resume_v1.txt'), 'utf-8');
const outputPath = process.argv[3] || path.join(MEMORY_DIR, 'resumes', 'resume_v1.docx');

console.log('开始生成简历 DOCX...');

// 解析简历文本为结构化数据
function parseResume(text) {
  const lines = text.split('\n').map(l => l.trim()).filter(l => l);
  
  const sections = {
    header: '',
    education: [],
    experience: [],
    projects: [],
    skills: [],
    awards: []
  };
  
  let currentSection = null;
  
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    
    if (line.startsWith('# ')) {
      sections.header = line.substring(2);
    } else if (line.includes('📱') || line.includes('📧') || line.includes('📍')) {
      // 联系信息已经在 header 中
    } else if (line === '## 教育背景') {
      currentSection = 'education';
    } else if (line === '## 实习经历' || line === '## 工作/实习经历') {
      currentSection = 'experience';
    } else if (line === '## 项目经历') {
      currentSection = 'projects';
    } else if (line === '## 技能与证书' || line === '## 技能') {
      currentSection = 'skills';
    } else if (line === '## 竞赛获奖' || line === '## 校园经历与获奖') {
      currentSection = 'awards';
    } else if (currentSection && line.startsWith('**')) {
      // 新的条目
      const item = { title: line, bullets: [] };
      sections[currentSection].push(item);
    } else if (currentSection && line.startsWith('- ') && sections[currentSection].length > 0) {
      // 要点
      const lastItem = sections[currentSection][sections[currentSection].length - 1];
      lastItem.bullets.push(line.substring(2));
    }
  }
  
  return sections;
}

const resume = parseResume(resumeText);

// 创建文档
async function createResumeDocx() {
  const children = [];
  
  // 标题（姓名）
  children.push(
    new Paragraph({
      heading: HeadingLevel.HEADING_1,
      alignment: AlignmentType.CENTER,
      spacing: { after: 200 },
      children: [new TextRun({ text: resume.header, size: 36, bold: true, font: "微软雅黑" })]
    })
  );
  
  // 联系信息
  const contactLines = resumeText.split('\n').find(l => l.includes('📱'));
  if (contactLines) {
    children.push(
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { after: 400 },
        children: [new TextRun({ text: contactLines.trim(), size: 22, font: "微软雅黑" })]
      })
    );
  }
  
  // 分隔线
  children.push(
    new Paragraph({
      border: { bottom: { color: "999999", space: 1, value: BorderStyle.SINGLE, size: 6 } },
      spacing: { after: 300 }
    })
  );
  
  // 教育背景
  if (resume.education.length > 0) {
    children.push(
      new Paragraph({
        heading: HeadingLevel.HEADING_2,
        spacing: { before: 300, after: 200 },
        children: [new TextRun({ text: "教育背景", size: 28, bold: true, font: "微软雅黑" })]
      })
    );
    
    resume.education.forEach(edu => {
      children.push(
        new Paragraph({
          spacing: { after: 100 },
          children: [new TextRun({ text: edu.title.replace(/\*\*/g, ''), size: 24, bold: true, font: "微软雅黑" })]
        })
      );
      
      edu.bullets.forEach(bullet => {
        children.push(
          new Paragraph({
            numbering: { reference: "bullets", level: 0 },
            spacing: { after: 80 },
            children: [new TextRun({ text: bullet, size: 22, font: "微软雅黑" })]
          })
        );
      });
    });
  }
  
  // 实习/工作经历
  if (resume.experience.length > 0) {
    children.push(
      new Paragraph({
        heading: HeadingLevel.HEADING_2,
        spacing: { before: 400, after: 200 },
        children: [new TextRun({ text: "实习经历", size: 28, bold: true, font: "微软雅黑" })]
      })
    );
    
    resume.experience.forEach(exp => {
      children.push(
        new Paragraph({
          spacing: { after: 100 },
          children: [new TextRun({ text: exp.title.replace(/\*\*/g, ''), size: 24, bold: true, font: "微软雅黑" })]
        })
      );
      
      exp.bullets.forEach(bullet => {
        children.push(
          new Paragraph({
            numbering: { reference: "bullets", level: 0 },
            spacing: { after: 80 },
            children: [new TextRun({ text: bullet, size: 22, font: "微软雅黑" })]
          })
        );
      });
    });
  }
  
  // 校园经历
  if (resume.projects && resume.projects.length > 0) {
    children.push(
      new Paragraph({
        heading: HeadingLevel.HEADING_2,
        spacing: { before: 400, after: 200 },
        children: [new TextRun({ text: "校园经历", size: 28, bold: true, font: "微软雅黑" })]
      })
    );
    
    resume.projects.forEach(proj => {
      children.push(
        new Paragraph({
          spacing: { after: 100 },
          children: [new TextRun({ text: proj.title.replace(/\*\*/g, ''), size: 24, bold: true, font: "微软雅黑" })]
        })
      );
      
      proj.bullets.forEach(bullet => {
        children.push(
          new Paragraph({
            numbering: { reference: "bullets", level: 0 },
            spacing: { after: 80 },
            children: [new TextRun({ text: bullet, size: 22, font: "微软雅黑" })]
          })
        );
      });
    });
  }
  
  // 项目经历
  if (resume.projects && resume.projects.filter(p => p.title.includes('大赛')).length > 0) {
    children.push(
      new Paragraph({
        heading: HeadingLevel.HEADING_2,
        spacing: { before: 400, after: 200 },
        children: [new TextRun({ text: "项目经历", size: 28, bold: true, font: "微软雅黑" })]
      })
    );
    
    resume.projects.filter(p => p.title.includes('大赛')).forEach(proj => {
      children.push(
        new Paragraph({
          spacing: { after: 100 },
          children: [new TextRun({ text: proj.title.replace(/\*\*/g, ''), size: 24, bold: true, font: "微软雅黑" })]
        })
      );
      
      proj.bullets.forEach(bullet => {
        children.push(
          new Paragraph({
            numbering: { reference: "bullets", level: 0 },
            spacing: { after: 80 },
            children: [new TextRun({ text: bullet, size: 22, font: "微软雅黑" })]
          })
        );
      });
    });
  }
  
  // 技能与证书
  if (resume.skills.length > 0) {
    children.push(
      new Paragraph({
        heading: HeadingLevel.HEADING_2,
        spacing: { before: 400, after: 200 },
        children: [new TextRun({ text: "技能与证书", size: 28, bold: true, font: "微软雅黑" })]
      })
    );
    
    resume.skills.forEach(skill => {
      skill.bullets.forEach(bullet => {
        children.push(
          new Paragraph({
            numbering: { reference: "bullets", level: 0 },
            spacing: { after: 80 },
            children: [new TextRun({ text: bullet, size: 22, font: "微软雅黑" })]
          })
        );
      });
    });
  }
  
  // 竞赛获奖
  if (resume.awards.length > 0) {
    children.push(
      new Paragraph({
        heading: HeadingLevel.HEADING_2,
        spacing: { before: 400, after: 200 },
        children: [new TextRun({ text: "竞赛获奖", size: 28, bold: true, font: "微软雅黑" })]
      })
    );
    
    resume.awards.forEach(award => {
      award.bullets.forEach(bullet => {
        children.push(
          new Paragraph({
            numbering: { reference: "bullets", level: 0 },
            spacing: { after: 80 },
            children: [new TextRun({ text: bullet, size: 22, font: "微软雅黑" })]
          })
        );
      });
    });
  }
  
  // 创建文档
  const doc = new Document({
    styles: {
      default: {
        document: {
          run: { font: "微软雅黑", size: 22 }
        }
      },
      paragraphStyles: [
        {
          id: "Heading1",
          name: "Heading 1",
          basedOn: "Normal",
          next: "Normal",
          quickFormat: true,
          run: { size: 36, bold: true, font: "微软雅黑" },
          paragraph: { spacing: { before: 240, after: 240 } }
        },
        {
          id: "Heading2",
          name: "Heading 2",
          basedOn: "Normal",
          next: "Normal",
          quickFormat: true,
          run: { size: 28, bold: true, font: "微软雅黑" },
          paragraph: { spacing: { before: 300, after: 200 } }
        }
      ]
    },
    numbering: {
      config: [
        {
          reference: "bullets",
          levels: [{
            level: 0,
            format: LevelFormat.BULLET,
            text: "•",
            alignment: AlignmentType.LEFT,
            style: {
              paragraph: { indent: { left: 720, hanging: 360 } }
            }
          }]
        }
      ]
    },
    sections: [{
      properties: {
        page: {
          size: {
            width: 11906,  // A4 width in DXA
            height: 16838  // A4 height in DXA
          },
          margin: {
            top: 1440,     // 1 inch
            right: 1440,
            bottom: 1440,
            left: 1440
          }
        }
      },
      children: children
    }]
  });
  
  // 生成文件
  const buffer = await Packer.toBuffer(doc);
  fs.writeFileSync(outputPath, buffer);
  
  console.log(`✓ 简历 DOCX 已生成: ${outputPath}`);
  console.log(`  文件大小: ${(buffer.length / 1024).toFixed(2)} KB`);
}

createResumeDocx().catch(err => {
  console.error('生成失败:', err);
  process.exit(1);
});
